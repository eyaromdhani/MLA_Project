"""Breast cancer risk app.   Run it from the project folder:   python -m streamlit run app/app.py"""
import json
import os
import subprocess
import sys
import uuid
from datetime import datetime

import altair as alt
import numpy as np
import pandas as pd
import streamlit as st

import assistant
import core
import style
import voice
from style import BENIGN, MALIGNANT, INK, MUTED

st.set_page_config(page_title="RoseCare", page_icon=str(core.ROOT / "app" / "icon.svg"), layout="wide")
style.apply()
state = st.session_state
state.setdefault("messages", [])
state.setdefault("dataset", "Mammographic Mass")


@st.cache_resource(show_spinner="Training the ANN on the training patients...")
def get_study(name):
    return core.load_study(name)


@st.cache_data(show_spinner=False)
def get_explanation(name, values):
    study = get_study(name)
    return core.explain(study, pd.DataFrame([values], columns=study["cols"]))


def choose_dataset():
    # "dataset" keeps the choice when the page changes; the widget has its own key
    chosen = st.segmented_control("Type of exam", core.DATASETS, default=state.dataset, key="dataset_widget",
                                  help="WDBC and Wisconsin Original: cells. Mammographic Mass: mammograms.")
    state.dataset = chosen or state.dataset
    return state.dataset


def group_counts(risk):
    groups = [core.risk_group(r) for r in risk]
    return {g: groups.count(g) for g in ("low", "medium", "high")}


def patient_sheet(name, label, row, risk, reasons, bi_rads=None):
    """Everything the assistant can use to reason about one patient."""
    study, threshold, group = get_study(name), core.THRESHOLDS[name], core.risk_group(risk)
    benign, malignant = core.typical(study, 0), core.typical(study, 1)
    same = np.array([core.risk_group(r) == group for r in study["risk"]])
    lines = [f"Dataset: {name}. {label}.", f"Risk given by the ANN: {core.percent(risk)} ({group} risk group).",
             f"Alert threshold of this dataset: {threshold:.0%}, so the model {'gives' if risk >= threshold else 'gives no'} alert.",
             f"Among the test patients of the {group} group, {int(study['y'][same].sum())} of {int(same.sum())} have cancer.",
             "Main reasons (SHAP effect on the risk), compared with the usual (median) training patients:"]
    for v, effect in reasons.head(8).items():
        lines.append(f"- {v} = {core.show_value(v, row[v].iloc[0])}, effect {effect:+.3f} "
                     f"(usual benign: {core.show_value(v, benign[v])}, usual malignant: {core.show_value(v, malignant[v])})")
    lines.append("What-if, risk of the ANN when only one variable takes its usual benign value:")
    lines += [f"- {v}: {core.percent(r)}" for v, r in core.what_if(study, row, reasons.head(4).index).items()]
    if name == "Mammographic Mass":
        lines.append(f"BI-RADS of the radiologist: {'missing' if pd.isna(bi_rads) else int(bi_rads)}. "
                     f"Suggested next step: {core.next_step(bi_rads, risk)}.")
        lines.append("Next step given by the app for this same patient with another BI-RADS (the ANN risk does not change): "
                     + "; ".join(f"BI-RADS {b} -> {core.next_step(b, risk)}" for b in range(1, 6))
                     + f"; missing -> {core.next_step(np.nan, risk)}.")
    else:
        lines.append("No BI-RADS and no automatic next step for cell exams.")
    return "\n".join(lines)


def dataset_sheet(name):
    """Real results of the selected dataset on the test patients, for several thresholds."""
    study = get_study(name)
    lines = [f"Selected dataset: {name}, {len(study['y'])} test patients, {int(study['y'].sum())} cancers. "
             f"Project threshold: {core.THRESHOLDS[name]:.0%} (chosen on the training patients with the F2-score)."]
    for t in sorted({0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.40, 0.50, 0.70}):
        e = core.count_errors(study["y"], study["risk"], t)
        lines.append(f"- threshold {t:.0%}: recall {e['recall']:.1%}, precision {e['precision']:.1%}, "
                     f"{e['missed']} missed cancers, {e['alarms']} false alarms")
    return "\n".join(lines)


# ---------- Dashboard ----------
def dashboard():
    st.title("Welcome, Doctor")
    st.markdown("An ANN reads the exam, gives an **explained risk score** and helps you see the urgent cases first.")
    name = choose_dataset()
    study = get_study(name)
    counts = group_counts(study["risk"])
    err = core.count_errors(study["y"], study["risk"], core.THRESHOLDS[name])

    left, right = st.columns([2.5, 1], gap="large")
    with left:
        a, b = st.columns([1, 1.25])
        with a:
            style.card("Test patients", [(len(study["y"]), "patients"), (int(study["y"].sum()), "real cancers")],
                       style.APRICOT, "cross", "The ANN never saw them during its training.")
        with b:
            style.card("Risk groups", [(counts["high"], "◆ high"), (counts["medium"], "▲ medium"), (counts["low"], "● low")],
                       style.ROSE, "ribbon", extra=style.group_strip(counts))
        c, d = st.columns([1.25, 1])
        with c:
            style.card("Cancers found", [(f"{err['recall']:.1%}", "recall"), (err["missed"], "missed cancers")],
                       style.MINT, "cell", f"Alert when the risk reaches {core.THRESHOLDS[name]:.0%}.")
        with d:
            style.card("False alarms", [(err["alarms"], "benign cases"), (f"{err['precision']:.1%}", "precision")],
                       style.LILAC, "drop", "The price to pay to miss fewer cancers.")

        st.subheader("How the risk is spread")
        data = pd.DataFrame({"risk": study["risk"], "diagnosis": np.where(study["y"] == 1, "Malignant", "Benign")})
        data["bin"] = (np.floor(data["risk"].clip(upper=0.999) * 10) / 10)
        bars = data.groupby(["bin", "diagnosis"]).size().reset_index(name="patients")
        bars["range"] = bars["bin"].map(lambda v: f"{v * 100:.0f}-{v * 100 + 10:.0f}%")
        order = [f"{i * 10}-{i * 10 + 10}%" for i in range(10)]
        st.altair_chart(alt.Chart(bars).mark_bar(cornerRadius=3, stroke="#FDF6F2", strokeWidth=2).encode(
            x=alt.X("range:N", sort=order, scale=alt.Scale(domain=order), title="Risk given by the ANN", axis=alt.Axis(labelAngle=0)),
            y=alt.Y("patients:Q", title="Patients"),
            color=alt.Color("diagnosis:N", title="Real diagnosis", legend=alt.Legend(orient="top"),
                            scale=alt.Scale(domain=["Benign", "Malignant"], range=[BENIGN, MALIGNANT])),
            tooltip=["range", "diagnosis", "patients"]).properties(height=260), width="stretch")

    with right:
        st.subheader("To see first")
        st.caption("Highest risk scores. Click to open the patient.")
        for i in np.argsort(-study["risk"])[:7]:
            if st.button(f"Patient {i + 1:03d}  ·  {core.percent(study['risk'][i])}", key=f"open{i}", width="stretch",
                         icon=":material/person:"):
                state.patient = int(i)
                st.switch_page(PATIENT)
        st.html('<p class="note">Student project, not a medical device. The doctor always decides.</p>')


# ---------- Patient ----------
def show_result(name, label, row, bi_rads=None, truth=None, key=""):
    study = get_study(name)
    risk = float(study["model"].predict_proba(row[study["cols"]])[0, 1])
    group = core.risk_group(risk)
    reasons = get_explanation(name, tuple(row[study["cols"]].iloc[0].astype(float)))
    row0 = row.iloc[0]
    left, right = st.columns([1, 1.25], gap="large")
    with left:
        with st.container(border=True):
            st.markdown(f"#### {label}")
            st.metric("Risk score", core.percent(risk))
            st.html(style.pill(group))
            style.gauge(risk, core.THRESHOLDS[name])
        if name == "Mammographic Mass":
            style.card("Suggested next step", [(core.next_step(bi_rads, risk), "from BI-RADS "
                       + ("(missing)" if pd.isna(bi_rads) else str(int(bi_rads))))], style.LILAC, "drop",
                       "BI-RADS gives the step. The ANN only asks for a review when it disagrees.")
        else:
            style.card("Suggested next step", [("Doctor's review", "no BI-RADS for cell exams")], style.LILAC, "drop", "The automatic next step only exists for mammograms.")
        if truth is not None and st.toggle("Show the real diagnosis", key=f"truth{key}"):
            alert = risk >= core.THRESHOLDS[name]
            verdict = {(True, 1): "cancer found", (False, 1): "missed cancer",
                       (True, 0): "false alarm", (False, 0): "correct, no alert"}[(alert, int(truth))]
            st.info(f"Real diagnosis: **{'malignant' if truth else 'benign'}** ({verdict})")
    with right:
        st.markdown("#### Why this score?")
        top = reasons.head(6).reset_index()
        top.columns = ["variable", "effect"]
        top["value"] = [core.show_value(v, row0[v]) for v in top["variable"]]
        top["label"] = top["variable"] + " = " + top["value"]
        top["direction"] = np.where(top["effect"] > 0, "More risk", "Less risk")
        st.altair_chart(alt.Chart(top).mark_bar(cornerRadius=4, height=20).encode(
            x=alt.X("effect:Q", title="Effect on the risk (SHAP value)"),
            y=alt.Y("label:N", sort=list(top["label"]), title=None, axis=alt.Axis(labelLimit=260)),
            color=alt.Color("direction:N", title=None, legend=alt.Legend(orient="top"),
                            scale=alt.Scale(domain=["Less risk", "More risk"], range=[BENIGN, MALIGNANT])),
            tooltip=["variable", "value", alt.Tooltip("effect:Q", format="+.3f")]).properties(height=300), width="stretch")
        st.caption("SHAP explains the decision of the model, not the medical cause of the cancer.")
        if st.button("Ask Rosa to explain this patient", icon=":material/forum:", type="primary", key=f"ask{key}"):
            state.sheet = patient_sheet(name, label, row, risk, reasons, bi_rads)
            state.sheet_dataset = name
            state.sheet_label = f"{label} ({name})"
            state.question = "Explain the risk score of this patient."
            st.switch_page(ASSISTANT)


def new_patient(name, study):
    if name == "Mammographic Mass":
        c = st.columns(5)
        values = {"age": c[0].number_input("Age", 18, 100, 55)}
        for col, variable in zip(c[1:4], ["shape", "margin", "density"]):
            options = [None] + list(core.LABELS[variable])
            values[variable] = col.selectbox(variable.capitalize(), options, index=1,
                                             format_func=lambda v, k=variable: "unknown" if v is None else core.LABELS[k][v])
        bi_rads = c[4].selectbox("BI-RADS (radiologist)", [None, 1, 2, 3, 4, 5], index=3,
                                 format_func=lambda v: "missing" if v is None else str(v))
        return pd.DataFrame([values]).astype(float), np.nan if bi_rads is None else bi_rads
    if name == "Wisconsin Original":
        st.caption("Each score goes from 1 (most normal) to 10 (most abnormal).")
        c = st.columns(3)
        return pd.DataFrame([{f: float(c[i % 3].slider(f.capitalize(), 1, 10, 2)) for i, f in enumerate(study["cols"])}]), None
    st.caption("The 30 measurements start from the average training patient. Change the values you want.")
    start = study["train"][study["cols"]].mean()
    bases = [c.replace("mean ", "") for c in study["cols"] if c.startswith("mean ")]
    table = pd.DataFrame({"mean": [start[f"mean {b}"] for b in bases], "error": [start[f"{b} error"] for b in bases],
                          "worst": [start[f"worst {b}"] for b in bases]}, index=pd.Index(bases, name="measurement"))
    number = st.column_config.NumberColumn(min_value=0.0, format="%.4f", required=True)
    edited = st.data_editor(table, column_config={c: number for c in table}, width="stretch")
    row = {f"mean {b}": edited.loc[b, "mean"] for b in bases} | {f"{b} error": edited.loc[b, "error"] for b in bases} \
        | {f"worst {b}": edited.loc[b, "worst"] for b in bases}
    return pd.DataFrame([row])[study["cols"]], None


def patient():
    st.title("Patient")
    name = choose_dataset()
    study = get_study(name)
    known, new = st.tabs(["Test patient", "New patient"])
    with known:
        n = len(study["y"])
        i = st.selectbox("Patient", range(n), index=min(state.get("patient", 0), n - 1),
                         format_func=lambda k: f"Patient {k + 1:03d}  ·  {core.percent(study['risk'][k])}")
        state.patient = i
        show_result(name, f"Patient {i + 1:03d}", study["X"].iloc[[i]],
                    study["bi_rads"].iloc[i] if study["bi_rads"] is not None else None, study["y"].iloc[i], "known")
    with new:
        row, bi_rads = new_patient(name, study)
        show_result(name, "New patient", row, bi_rads, key="new")


# ---------- Results ----------
MODEL_F1 = pd.DataFrame({"WDBC": [0.9713, 0.9655, 0.9609, 0.9510], "Wisconsin Original": [0.9468, 0.9389, 0.9433, 0.9453],
                         "Mammographic Mass": [0.7846, 0.7888, 0.7938, 0.7408]},
                        index=["ANN", "Logistic regression", "SVM", "Random forest"])       # section 4.1.6
TAGUCHI = pd.DataFrame({"First ANN": [0.9677, 0.9480, 0.7788], "Taguchi (9 runs)": [0.9675, 0.9538, 0.7891],
                        "Grid search (81 runs)": [0.9732, 0.9538, 0.7919]}, index=core.DATASETS)   # section 4.2.6


def results():
    st.title("Results")
    name = choose_dataset()
    study = get_study(name)
    t1, t2, t3 = st.tabs(["Decision threshold", "Comparison of models", "Taguchi tuning"])
    with t1:
        st.markdown("Move the threshold to see the **recall / precision trade-off**: fewer missed cancers, more false alarms.")
        threshold = st.slider("Alert when the risk reaches", 0.05, 0.95, core.THRESHOLDS[name], 0.05, key=f"thr{name}")
        err = core.count_errors(study["y"], study["risk"], threshold)
        c = st.columns(4)
        c[0].metric("Recall", f"{err['recall']:.1%}", border=True)
        c[1].metric("Precision", f"{err['precision']:.1%}", border=True)
        c[2].metric("Missed cancers", err["missed"], border=True)
        c[3].metric("False alarms", err["alarms"], border=True)
        grid = np.arange(0.05, 0.96, 0.05).round(2)
        curve = pd.DataFrame([{"threshold": t, "Missed cancers": e["missed"], "False alarms": e["alarms"]}
                              for t in grid for e in [core.count_errors(study["y"], study["risk"], t)]])
        long = curve.melt("threshold", var_name="error", value_name="patients")
        lines = alt.Chart(long).mark_line(strokeWidth=2, point=alt.OverlayMarkDef(size=60)).encode(
            x=alt.X("threshold:Q", title="Threshold", axis=alt.Axis(format="%")), y=alt.Y("patients:Q", title="Test patients"),
            color=alt.Color("error:N", title=None, legend=alt.Legend(orient="top"),
                            scale=alt.Scale(domain=["False alarms", "Missed cancers"], range=[BENIGN, MALIGNANT])),
            tooltip=[alt.Tooltip("threshold:Q", format=".0%"), "error", "patients"])
        rule = alt.Chart(pd.DataFrame({"threshold": [threshold]})).mark_rule(color=INK, strokeDash=[5, 4]).encode(x="threshold:Q")
        st.altair_chart((lines + rule).properties(height=280), width="stretch")
        st.caption(f"The project threshold ({core.THRESHOLDS[name]:.0%}) was chosen on the training patients with the F2-score. "
                   "This slider is only a demonstration on the test patients.")
    with t2:
        st.markdown("F1-score in cross-validation on the training patients (section 4.1.6).")
        data = MODEL_F1[name].rename_axis("model").reset_index(name="F1")
        base = alt.Chart(data).encode(y=alt.Y("model:N", sort="-x", title=None, axis=alt.Axis(labelLimit=200)),
                                      x=alt.X("F1:Q", scale=alt.Scale(domain=[0, 1.08]), title="F1-score"))
        bars = base.mark_bar(cornerRadiusEnd=4, height=22).encode(
            color=alt.condition(alt.datum.model == "ANN", alt.value(MALIGNANT), alt.value("#C9B3BE")),
            tooltip=["model", alt.Tooltip("F1:Q", format=".3f")])
        text = base.mark_text(align="left", dx=6, color=INK).encode(text=alt.Text("F1:Q", format=".3f"))
        st.altair_chart((bars + text).properties(height=200), width="stretch")
        st.info("The gaps are small: the ANN is the best or close to the best, but we cannot say that it is clearly better.")
    with t3:
        st.markdown("Taguchi tests **9 well-chosen settings instead of 81**. F1-score in cross-validation (section 4.2.6).")
        c = st.columns(3)
        for col, (label, value) in zip(c, TAGUCHI.loc[name].items()):
            col.metric(label, f"{value:.3f}", border=True)
        p = core.TUNED[name]
        st.dataframe(pd.DataFrame({"Setting": ["Hidden neurons", "Activation", "Alpha (regularization)", "Learning rate"],
                                   "Best value": [str(p["hidden_layer_sizes"][0]), p["activation"], str(p["alpha"]),
                                                  str(p["learning_rate_init"])]}), hide_index=True, width="stretch")
        st.info("Taguchi comes very close to the full search with nine times fewer runs. The gain over the first ANN is very small.")


# ---------- Pipeline ----------
@st.cache_data(show_spinner="Reading MLflow...")
def history(version):
    import mlflow
    mlflow.set_tracking_uri(os.environ.get("MLFLOW_TRACKING_URI", f"sqlite:///{(core.ROOT / 'mlflow.db').as_posix()}"))
    runs = mlflow.search_runs(experiment_names=["breast-cancer-ann"], max_results=15)
    if runs.empty:
        return runs
    names = {"start_time": "Date", "tags.mlflow.runName": "Run", "params.threshold": "Threshold",
             "metrics.recall": "Recall", "metrics.precision": "Precision", "metrics.f1": "F1", "metrics.roc_auc": "AUC"}
    here = datetime.now().astimezone().tzinfo
    runs["start_time"] = runs["start_time"].dt.tz_convert(here).dt.strftime("%d/%m/%Y %H:%M")
    return runs[[c for c in names if c in runs]].rename(columns=names)


def pipeline_page():
    st.title("Automated pipeline")
    st.markdown("**Prefect** runs the steps in order. **MLflow** keeps the settings, the scores and the model of each run.")
    steps = [("1. Load", "tries again if it fails"), ("2. Check and fix", "missing, impossible, copies"),
             ("3. Train", "the tuned ANN"), ("4. Evaluate", "cross-validation"), ("5. Save", "in MLflow")]
    st.html('<div class="steps">' + "".join(f"<div><b>{a}</b><span>{b}</span></div>" for a, b in steps) + "</div>")
    name = choose_dataset()
    damaged = st.toggle("Damage the data on purpose", disabled=name != "WDBC",
                        help="Robustness test, only for WDBC: 40 missing values, 20 impossible values and 10 copied rows.")
    damaged = damaged and name == "WDBC"
    if st.button("Run the pipeline", type="primary", icon=":material/play_arrow:"):
        command = [sys.executable, str(core.ROOT / "app" / "pipeline.py"), name] + (["--damaged"] if damaged else [])
        with st.spinner("The five steps are running, please wait..."):
            try:
                done = subprocess.run(command, cwd=core.ROOT, capture_output=True, text=True, timeout=300,
                                      encoding="utf-8", errors="replace", env={**os.environ, "PYTHONIOENCODING": "utf-8"})
                line = next((l for l in done.stdout.splitlines() if l.startswith("RESULT ")), None)
                error = done.stderr
            except subprocess.TimeoutExpired:
                line, error = None, "The pipeline took more than 5 minutes."
        if line:
            state.run = (name, damaged, json.loads(line[7:]))
            state.runs = state.get("runs", 0) + 1
        else:
            state.pop("run", None)
            st.error("The pipeline did not finish.")
            with st.expander("Technical details"):
                st.code(error[-2500:])
    if "run" in state:
        run_name, run_damaged, r = state.run
        st.success(f"Last run: {run_name}{' (damaged, then repaired)' if run_damaged else ''}")
        c = st.columns(6)
        for col, (label, value) in zip(c, [("Missing values", r["missing"]), ("Impossible values", r["impossible"]),
                                           ("Copies", r["copies"]), ("Recall", f"{r['recall']:.3f}"),
                                           ("Precision", f"{r['precision']:.3f}"), ("AUC", f"{r['roc_auc']:.3f}")]):
            col.metric(label, value, border=True)
    st.subheader("History")
    try:
        table = history(state.get("runs", 0))
    except Exception:
        table = pd.DataFrame()
    if table.empty:
        st.info("No run saved yet. Run the pipeline to create the first one.")
    else:
        number = st.column_config.NumberColumn(format="%.3f")
        st.dataframe(table, hide_index=True, width="stretch", column_config={k: number for k in ["Recall", "Precision", "F1", "AUC"]})


# ---------- Assistant ----------
def saved_key():
    try:
        key = st.secrets.get("GEMINI_API_KEY", "")
    except Exception:
        key = ""
    key = key or os.environ.get("GEMINI_API_KEY", "")
    return "" if key == "your-key-here" else key


def assistant_page():
    st.title("Rosa, your assistant")
    st.markdown("Ask anything about a patient, breast cancer exams or the project. Rosa explains, the doctor decides.")
    key = saved_key() or state.get("typed_key", "")
    if not key:
        with st.container(border=True):
            st.markdown("**Connect Gemini (free).** Create a key on [Google AI Studio](https://aistudio.google.com/apikey), then paste it here.")
            typed = st.text_input("Gemini API key", type="password", help="Kept only during this session.")
            if typed:
                state.typed_key = typed.strip()
                st.rerun()
    left, right = st.columns([2.6, 1], gap="large")
    with right:
        style.card("Patient in the chat", [(state.get("sheet_label", "None"), "")], style.ROSE, "ribbon",
                   "" if "sheet" in state else "Open a patient, then click on Ask Rosa.")
        state.voice = st.toggle("Voice", key="voice_on", value=True, persist_state="session",
                                help="New answers are read aloud. The Listen button works in both cases.")
        if state.messages and st.button("New chat", icon=":material/restart_alt:", width="stretch"):
            state.messages = []
            st.rerun()
        st.html('<p class="note">With the free plan, Google can use the messages to improve its products. '
                'Never type the data of a real patient.</p>')
    typed = st.chat_input("Write your question, or click on the microphone to speak", disabled=not key,
                          submit_mode="disable", accept_audio=True)
    question = typed.text.strip() if typed else None
    if key:
        question = question or state.pop("question", None)
    audio = typed.audio if typed else None
    with left:
        if not state.messages and not question and not audio:
            st.info("Write your question below, or click on the microphone to speak. To talk about a patient, open the Patient page and click on Ask Rosa.")
        for m in state.messages:
            with st.chat_message(m["role"], avatar=":material/ecg_heart:" if m["role"] == "assistant" else None):
                st.markdown(m["content"])
                if m["role"] == "assistant":
                    busy = bool(question or audio)
                    is_new = m is state.messages[-1] and not busy
                    voice.player(m["content"], m["id"], auto=state.voice and is_new, mute=busy or not state.voice)
        if audio:
            with st.spinner("Rosa is listening..."):
                try:
                    question = f"{question or ''} {assistant.transcribe(key, audio.getvalue())}".strip()
                except assistant.AssistantError as e:
                    question = None
                    st.error(str(e))
        if question:
            st.chat_message("user").markdown(question)
            with st.chat_message("assistant", avatar=":material/ecg_heart:"), st.spinner("Rosa is thinking..."):
                try:
                    answer = assistant.ask(key, state.messages + [{"role": "user", "content": question}], state.get("sheet"),
                                           dataset_sheet(state.sheet_dataset if "sheet" in state else state.dataset))
                except assistant.AssistantError as e:
                    answer = None
                    st.error(str(e))
            if answer:
                state.messages += [{"role": "user", "content": question},
                                   {"role": "assistant", "content": answer, "id": uuid.uuid4().hex}]
                st.rerun()                 # draws the answer with its voice button


PATIENT = st.Page(patient, title="Patient", icon=":material/person_search:")
ASSISTANT = st.Page(assistant_page, title="Assistant", icon=":material/forum:", url_path="assistant")
page = st.navigation({
    "Care": [st.Page(dashboard, title="Dashboard", icon=":material/dashboard:", default=True), PATIENT, ASSISTANT],
    "Project": [st.Page(results, title="Results", icon=":material/monitoring:"),
                st.Page(pipeline_page, title="Pipeline", icon=":material/account_tree:", url_path="pipeline")],
})
st.logo(str(core.ROOT / "app" / "logo.svg"), size="large", icon_image=str(core.ROOT / "app" / "icon.svg"))
with st.sidebar:
    st.caption("Breast cancer risk with an explained ANN")
page.run()
