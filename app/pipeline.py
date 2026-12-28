"""Automated pipeline (Prefect + MLflow), same steps as section 6 of the notebook.

Run it alone:   python app/pipeline.py "WDBC"
With defects:   python app/pipeline.py "WDBC" --damaged
"""
import argparse
import json
import logging
import os

os.environ.setdefault("PREFECT_LOGGING_LEVEL", "ERROR")
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import mlflow
import numpy as np
import pandas as pd
from prefect import flow, task
from sklearn.metrics import (ConfusionMatrixDisplay, accuracy_score, confusion_matrix, f1_score,
                             precision_score, recall_score, roc_auc_score)
from sklearn.model_selection import RepeatedStratifiedKFold, StratifiedGroupKFold, cross_val_predict

import core

logging.getLogger("mlflow").setLevel(logging.ERROR)
EXPERIMENT = "breast-cancer-ann"


def damage(df):
    """40 missing values, 20 impossible values and 10 copied rows, added on purpose (WDBC only)."""
    rng = np.random.default_rng(core.RANDOM_STATE)
    df = df.copy()
    for k, cell in enumerate(rng.choice(len(df) * 30, size=60, replace=False)):
        df.iat[cell // 30, cell % 30] = np.nan if k < 40 else -999
    return pd.concat([df, df.sample(10, random_state=core.RANDOM_STATE)], ignore_index=True)


@task(retries=2, retry_delay_seconds=5)
def load(name):
    return core.read_raw(name)


@task
def check_and_fix(df, name):
    return core.check_and_fix(df, name)


@task
def train(train_df, name):
    return core.build(name).fit(train_df[core.features(name, train_df)], train_df["malignant"])


@task
def evaluate(train_df, name):
    X, y = train_df[core.features(name, train_df)], train_df["malignant"]
    if name == "Wisconsin Original":
        folds = StratifiedGroupKFold(n_splits=10, shuffle=True, random_state=core.RANDOM_STATE).split(
            X, y, train_df["sample id"])
    else:
        folds = list(RepeatedStratifiedKFold(n_splits=10, n_repeats=3, random_state=core.RANDOM_STATE).split(X, y))[:10]
    risk = cross_val_predict(core.build(name), X, y, cv=folds, method="predict_proba", n_jobs=4)[:, 1]
    pred = (risk >= core.THRESHOLDS[name]).astype(int)
    scores = {"accuracy": accuracy_score(y, pred), "recall": recall_score(y, pred),
              "precision": precision_score(y, pred), "f1": f1_score(y, pred), "roc_auc": roc_auc_score(y, risk)}
    return scores, confusion_matrix(y, pred)


@task
def save(run_name, name, model, defects, scores, cm):
    with mlflow.start_run(run_name=run_name):
        mlflow.log_params({"dataset": name, "threshold": core.THRESHOLDS[name], **core.TUNED[name]})
        mlflow.log_metrics({**{f"defects_{k}": v for k, v in defects.items()}, **scores})
        fig, ax = plt.subplots(figsize=(4, 4))
        ConfusionMatrixDisplay(cm, display_labels=["Benign", "Malignant"]).plot(cmap="RdPu", colorbar=False, ax=ax)
        mlflow.log_figure(fig, "confusion_matrix.png")
        plt.close(fig)
        mlflow.sklearn.log_model(model, name="model", serialization_format="cloudpickle")


@flow(name=EXPERIMENT)
def pipeline(name, damaged=False):
    df = load(name)
    if damaged:
        df = damage(df)
    df, defects = check_and_fix(df, name)
    train_df, _ = core.split(df, name)                 # the test patients are left aside
    model = train(train_df, name)
    scores, cm = evaluate(train_df, name)
    save(f"{name} (damaged)" if damaged else name, name, model, defects, scores, cm)
    return {**defects, **scores}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("dataset", choices=core.DATASETS)
    parser.add_argument("--damaged", action="store_true")
    args = parser.parse_args()
    if args.damaged and args.dataset != "WDBC":
        parser.error("--damaged only works with WDBC")
    os.chdir(core.ROOT)
    mlflow.set_tracking_uri(os.environ.get("MLFLOW_TRACKING_URI", "sqlite:///mlflow.db"))
    mlflow.set_experiment(EXPERIMENT)
    print("RESULT " + json.dumps(pipeline(args.dataset, damaged=args.damaged)))
