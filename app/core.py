"""Data, tuned ANN models, risk score and explanations (same settings as the notebook)."""
from pathlib import Path
import warnings

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.datasets import load_breast_cancer
from sklearn.impute import SimpleImputer
from sklearn.model_selection import StratifiedGroupKFold, train_test_split
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[1]
RANDOM_STATE = 42

# Results of the Taguchi tuning (section 4.2.5) and of the threshold study (section 4.2.7)
TUNED = {
    "WDBC": dict(hidden_layer_sizes=(16,), activation="relu", alpha=0.01, learning_rate_init=0.001),
    "Wisconsin Original": dict(hidden_layer_sizes=(8,), activation="relu", alpha=1.0, learning_rate_init=0.001),
    "Mammographic Mass": dict(hidden_layer_sizes=(8,), activation="logistic", alpha=1.0, learning_rate_init=0.001),
}
THRESHOLDS = {"WDBC": 0.20, "Wisconsin Original": 0.15, "Mammographic Mass": 0.25}
DATASETS = list(TUNED)

CELL_FEATURES = ["clump thickness", "cell size uniformity", "cell shape uniformity", "marginal adhesion",
                 "epithelial cell size", "bare nuclei", "bland chromatin", "normal nucleoli", "mitoses"]
MAMMO_FEATURES = ["age", "shape", "margin", "density"]
LABELS = {"shape": {1: "round", 2: "oval", 3: "lobular", 4: "irregular"},
          "margin": {1: "circumscribed", 2: "microlobulated", 3: "obscured", 4: "ill-defined", 5: "spiculated"},
          "density": {1: "high", 2: "iso", 3: "low", 4: "fat-containing"}}
NEXT_STEP = {1: "Routine screening", 2: "Routine screening", 3: "Follow-up in about 6 months",
             4: "Biopsy", 5: "Biopsy"}


# ---------- Data ----------
def read_raw(name):
    if name == "WDBC":
        d = load_breast_cancer(as_frame=True)
        return d.data.assign(malignant=(d.target == 0).astype(int))
    folder = ROOT / "data" / "external"
    if name == "Wisconsin Original":
        df = pd.read_csv(folder / "breast-cancer-wisconsin.data", header=None, na_values="?",
                         names=["sample id"] + CELL_FEATURES + ["class"])
        return df.assign(malignant=df["class"].map({2: 0, 4: 1})).drop(columns="class")
    return pd.read_csv(folder / "mammographic_masses.data", header=None, na_values="?",
                       names=["bi-rads"] + MAMMO_FEATURES + ["malignant"])


def valid_ranges(name, df):
    if name == "WDBC":
        return {c: (0, np.inf) for c in df.columns if c != "malignant"}
    if name == "Wisconsin Original":
        return {c: (1, 10) for c in CELL_FEATURES}
    return {"bi-rads": (1, 5), "age": (0, 120), "shape": (1, 4), "margin": (1, 5), "density": (1, 4)}


def check_and_fix(df, name):
    """Counts the defects, removes the copies, and turns impossible values into missing values."""
    ranges = valid_ranges(name, df)
    has_copies = name != "Mammographic Mass"           # no id there: identical rows can be different patients
    copies = int(df.duplicated().sum()) if has_copies else 0
    if has_copies:
        df = df.drop_duplicates().reset_index(drop=True)
    wrong = pd.DataFrame({c: df[c].notna() & ~df[c].between(lo, hi) for c, (lo, hi) in ranges.items()})
    defects = {"missing": int(df[list(ranges)].isna().sum().sum()), "impossible": int(wrong.values.sum()),
               "copies": copies}
    df = df.copy()
    df[list(ranges)] = df[list(ranges)].mask(wrong)
    return df, defects


def features(name, df):
    if name == "WDBC":
        return [c for c in df.columns if c != "malignant"]
    return CELL_FEATURES if name == "Wisconsin Original" else MAMMO_FEATURES


def split(df, name):
    """Same 80/20 split as the notebook. In Wisconsin Original, one id always stays on one side."""
    if name == "Wisconsin Original":
        folds = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)
        tr, te = next(folds.split(df, df["malignant"], df["sample id"]))
        return df.iloc[tr], df.iloc[te]
    return train_test_split(df, test_size=0.20, stratify=df["malignant"], random_state=RANDOM_STATE)


# ---------- Model ----------
def build(name):
    if name == "Mammographic Mass":
        prep = ColumnTransformer([
            ("numeric", make_pipeline(SimpleImputer(strategy="median"), StandardScaler()), ["age", "density"]),
            ("category", make_pipeline(SimpleImputer(strategy="most_frequent"),
                                       OneHotEncoder(handle_unknown="ignore")), ["shape", "margin"])])
    else:
        prep = make_pipeline(SimpleImputer(strategy="median"), StandardScaler())
    return make_pipeline(prep, MLPClassifier(max_iter=2000, random_state=RANDOM_STATE, **TUNED[name]))


def load_study(name):
    """Trains the tuned ANN on the training patients and scores the test patients."""
    df, _ = check_and_fix(read_raw(name), name)
    train, test = split(df, name)
    cols = features(name, df)
    model = build(name).fit(train[cols], train["malignant"])
    test = test.reset_index(drop=True)
    return {"model": model, "cols": cols, "train": train, "X": test[cols], "y": test["malignant"],
            "risk": model.predict_proba(test[cols])[:, 1],
            "bi_rads": test["bi-rads"] if "bi-rads" in test else None}


# ---------- Risk and explanation ----------
def risk_group(r):
    return "low" if r < 0.10 else "high" if r > 0.50 else "medium"


def next_step(bi_rads, r):
    if pd.isna(bi_rads):
        return "Ask the radiologist"
    if bi_rads <= 3 and risk_group(r) == "high":
        return "Review by a doctor (disagreement)"
    return NEXT_STEP[int(bi_rads)]


def show_value(variable, x):
    if pd.isna(x):
        return "unknown"
    return LABELS.get(variable, {}).get(x, f"{x:.0f}" if x >= 100 else f"{x:.3g}")


def percent(risk):
    """No risk is ever shown as exactly 0% or 100%."""
    return "> 99%" if risk > 0.99 else "< 1%" if risk < 0.01 else f"{risk:.0%}"


def explain(study, row):
    """SHAP values of one patient, the strongest first."""
    import shap
    model, cols = study["model"], study["cols"]
    background = study["train"][cols].sample(50, random_state=RANDOM_STATE).values
    predict = lambda a: model.predict_proba(pd.DataFrame(a, columns=cols))[:, 1]
    values = shap.Explainer(predict, background, seed=RANDOM_STATE)(row[cols].values.astype(float), silent=True).values[0]
    return pd.Series(values, index=cols).sort_values(key=abs, ascending=False)


def typical(study, label):
    """Usual values of the benign (0) or malignant (1) training patients."""
    group = study["train"][study["train"]["malignant"] == label][study["cols"]]
    return pd.Series({c: group[c].mode()[0] if c in ("shape", "margin") else group[c].median() for c in study["cols"]})


def what_if(study, row, variables):
    """Risk given by the ANN if one variable had the usual benign value, the others staying the same."""
    benign, risks = typical(study, 0), {}
    for v in variables:
        changed = row[study["cols"]].copy()
        changed[v] = benign[v]
        risks[v] = float(study["model"].predict_proba(changed)[0, 1])
    return risks


def count_errors(y, risk, threshold):
    y, pred = np.asarray(y), np.asarray(risk) >= threshold
    missed, alarms = int(((~pred) & (y == 1)).sum()), int((pred & (y == 0)).sum())
    found = int((pred & (y == 1)).sum())
    return {"recall": found / max(found + missed, 1), "precision": found / max(found + alarms, 1),
            "accuracy": 1 - (missed + alarms) / len(y), "missed": missed, "alarms": alarms}
