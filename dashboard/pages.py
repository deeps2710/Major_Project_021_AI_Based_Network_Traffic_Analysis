"""Five offline research and traffic-analysis views."""
import hashlib

import pandas as pd
import streamlit as st

from dashboard.charts import SHORT, chart
from dashboard.shared import read, detector, saved_chart, table, metrics_panel, original_image, page_intro
from src.inference import MODELS, HYBRIDS, InputError, result_dir, score_description, validate_csv, predict, prediction_csv
from src.paths import ROOT

COMPARISON = "results/comparison/phase4/"
METRICS = ["accuracy", "precision", "recall", "f1_score", "roc_auc", "average_precision", "false_positive_rate", "false_negative_rate"]
LABELS = {"accuracy": "Accuracy %", "precision": "Precision %", "recall": "Recall %", "f1_score": "F1 %", "roc_auc": "ROC-AUC %", "average_precision": "AP %", "false_positive_rate": "FPR %", "false_negative_rate": "FNR %"}


def selection():
    return read(COMPARISON + "final_model_selection.json")["final_recommended_model"]


def comparison_table(frame, metrics=METRICS):
    display = frame[["model_display_name", *metrics, "inference_time_seconds"]].copy()
    display[metrics] = display[metrics] * 100
    display = display.rename(columns={"model_display_name": "Model", **LABELS, "inference_time_seconds": "Inference (s)"})
    display["Model"] = frame.model.map(SHORT).to_numpy()
    styled = display.style.apply(lambda row: ["background-color:#EAF3F6;font-weight:600" if row["Model"] == SHORT[selection()] else "" for _ in row], axis=1)
    table(styled, column_config={col: st.column_config.NumberColumn(format="%.3f") for col in display.columns if col != "Model"})
    st.caption("RF · Random Forest   |   XGB · XGBoost   |   IF · Isolation Forest   |   AE · Autoencoder. Shaded row: validation selection.")


def overview():
    page_intro("Overview", "Saved CICIDS2017 research data and standard test experiments · offline analysis", "Research overview")
    summary = read("results/dataset/dataset_summary.json")
    selected = selection()
    comparison = read(COMPARISON + "model_comparison.csv")
    metrics = comparison.set_index("model").loc[selected].to_dict()
    with st.container(border=True, key="research_stats"):
        cols = st.columns(4)
        for col, label, val in zip(cols, ["Original records", "Model features", "Benign records", "Malicious records"], [summary["original_records"], summary["experiments"]["standard"]["model_feature_count"], summary["original_benign_records"], summary["original_malicious_records"]]):
            col.metric(label, f"{val:,}")
        st.caption("78 source numeric features → 77 input features → 69 retained features. Counts above describe all eight source files.")
    st.subheader("Selected model · " + MODELS[selected])
    metrics_panel(metrics)
    st.caption("Standard test: 40,003 records. Recommendation fixed on validation F1, then FPR and recall. Test results did not select the model.")
    left, right = st.columns(2)
    with left:
        st.image(saved_chart("bar", (["Benign", "Malicious"], [summary["original_benign_records"], summary["original_malicious_records"]]), "Original dataset class distribution"), width="stretch")
    with right:
        counts = {k: v for k, v in summary["original_category_counts"].items() if k != "BENIGN"}
        counts = dict(sorted(counts.items(), key=lambda x: x[1], reverse=True))
        st.image(saved_chart("bar", (list(counts), list(counts.values())), "Original attack categories"), width="stretch")
    st.subheader("Model performance summary")
    comparison_table(comparison, ["precision", "recall", "f1_score", "false_positive_rate"])
    cfg = read("results/hybrid/" + selected + "/hyperparameters.json")
    st.write(f"Frozen weighted fusion: {cfg['supervised_weight']:.0%} XGBoost and {cfg['anomaly_weight']:.0%} normalized Isolation Forest. Malicious when score ≥ {cfg['selected_threshold']:.4g}.")
    st.caption("The fusion score is not a probability. Phase 4 selected this model before dashboard development; its historical selection file is preserved unchanged.")


def traffic():
    page_intro("Traffic Analysis", "Offline CSV inference · no training · files remain in session memory", "Analyze traffic")
    source = st.radio("Traffic source", ["Upload CSV", "Provided sample"], horizontal=True, key="source")
    payload = None
    if source == "Upload CSV":
        uploaded = st.file_uploader("Network flow CSV", type=["csv"], key="upload", help="UTF-8, comma separated. Maximum 20 MiB, 50,000 rows and 150 columns.")
        if uploaded is not None:
            payload = uploaded.getvalue()
            st.caption(f"Input file: {uploaded.name}")
    else:
        payload = (ROOT / "data/samples/dashboard_sample.csv").read_bytes()
        st.caption("Provided input-only sample: 200 standard-test flow records. Its separate research label manifest is not used for dashboard inference or evaluation.")
    names = list(MODELS)
    model = st.selectbox("Model configuration", names, index=names.index(selection()), format_func=MODELS.get, key="traffic_model")
    root = result_dir(model).relative_to(ROOT).as_posix()
    config = read(root + ("/hyperparameters.json" if model in HYBRIDS else "/frozen_threshold.json"))
    st.write(score_description(model))
    st.caption(f"Standard experiment · malicious when score ≥ {config['selected_threshold']:.6g} · 69 retained features")
    if model in HYBRIDS:
        st.caption(f"{config['strategy'].title()} fusion · supervised weight {config['supervised_weight']:.2f} · anomaly weight {config['anomaly_weight']:.2f}")
    schema = read("results/dataset/standard_feature_schema.json")
    with st.expander("CSV requirements and fitted feature schema"):
        st.write("Include all 77 input columns below in any order. Extra columns are preserved but excluded from prediction. Blank/NaN/infinite cells use saved training medians; invalid text and rows without finite features are rejected. Labels are optional: Label, binary_label, actual_binary_label, attack_category or original_attack_category. Use 0/1, Benign/Attack/Malicious, or a known CICIDS2017 category. Conflicting or unrecognized labels disable evaluation.")
        st.write(", ".join(schema["input_features"]))
        st.caption("Downloads prefix original fields with input: and quote formula-like text for safe spreadsheet opening. Predictions are binary; supplied category labels are never inferred.")
    signature = (hashlib.sha256(payload).hexdigest(), model) if payload is not None else None
    if st.session_state.get("analysis_signature") != signature:
        st.session_state.pop("analysis", None)
    if payload is None:
        st.info("Choose a CSV or the provided sample to begin.")
        return
    try:
        validated = validate_csv(payload, schema["input_features"])
    except InputError as exc:
        st.error(str(exc))
        return
    st.success(f"Validated {len(validated.frame):,} records and all 77 required input columns.")
    for note in validated.notes:
        st.caption(note)
    with st.expander("Input preview", expanded=True):
        preview_columns = ["Destination Port", "Flow Duration", "Total Fwd Packets", "Total Backward Packets", "Flow Bytes/s", "Flow Packets/s"]
        table(validated.frame[preview_columns].head(10), height=220)
        st.caption("First 10 records, six representative flow features. All 77 required columns were validated and are used by the saved pipeline.")
    if st.button("Analyze traffic", type="primary", key="analyze"):
        st.session_state.pop("analysis", None)
        with st.spinner("Applying the saved preprocessing and model configuration…"):
            loaded = detector(model)
            output, metrics, elapsed = predict(validated, loaded)
            # Results are session-local, never a shared cache or disk file.
            st.session_state["analysis"] = (output, metrics, elapsed)
            st.session_state["analysis_signature"] = signature
    if "analysis" not in st.session_state:
        return
    output, metrics, elapsed = st.session_state["analysis"]
    malicious = int(output.predicted_binary_label.sum())
    st.subheader("Prediction results")
    with st.container(border=True, key="traffic_summary"):
        cols = st.columns(4)
        for col, label, val in zip(cols, ["Analyzed records", "Predicted benign", "Predicted malicious", "Malicious share"], [f"{len(output):,}", f"{len(output) - malicious:,}", f"{malicious:,}", f"{malicious / len(output):.2%}"]):
            col.metric(label, val)
    st.caption(f"Inference execution: {elapsed:.4f} s (preprocessing + model scoring; excludes loading, parsing and rendering). Predictions: Malicious = 1, Benign = 0.")
    if metrics is not None:
        st.subheader("Evaluation against supplied labels")
        metrics_panel(metrics)
        st.caption("Computed only from this input's valid labels. Undefined division metrics use 0; ROC-AUC is unavailable for single-class inputs.")
    else:
        st.info("No consistent, valid ground-truth labels supplied. Prediction counts and scores are available; accuracy, precision, recall and F1 are not calculated.")
    left, right = st.columns(2)
    with left:
        st.image(chart("bar", (["Benign", "Malicious"], [len(output) - malicious, malicious]), "Prediction distribution"), width="stretch")
    with right:
        st.image(chart("hist", (output.model_score.to_numpy(), config["selected_threshold"]), "Prediction score distribution"), width="stretch")
    st.subheader("Flow records")
    controls = st.columns([1, 1, 2])
    label = controls[0].selectbox("Predicted label", ["Malicious", "All", "Benign"], key="filter_label")
    minimum = controls[1].number_input("Minimum model score", value=float(output.model_score.min()), format="%.6f", key="minimum_" + signature[0] + model)
    search = controls[2].text_input("Search source fields or row number", key="search")
    filtered = output.loc[output.model_score >= minimum]
    if label != "All":
        filtered = filtered.loc[filtered.predicted_label == label]
    if search:
        search_columns = ["row_number", *[c for c in filtered.columns if c.startswith("input:")]]
        mask = pd.Series(False, index=filtered.index)
        for col in search_columns:
            mask |= filtered[col].astype(str).str.contains(search, regex=False, case=False, na=False)
        filtered = filtered.loc[mask]
    default = ["row_number", "predicted_label", "model_score", "input:Destination Port", "input:Flow Duration", "input:Total Fwd Packets"]
    defaults = [c for c in default if c in output.columns]
    extra_fields = [c for c in output.columns if c not in defaults and c.startswith("input:") and c.removeprefix("input:").casefold() in {"label", "attack_category", "original_attack_category", "source ip", "destination ip"}]
    with st.expander("Visible table columns"):
        columns = st.multiselect("Result columns", output.columns.tolist(), default=defaults + extra_fields)
    names = {"row_number": "Row", "predicted_label": "Prediction", "model_score": "Score", "input:Destination Port": "Destination port", "input:Flow Duration": "Duration (µs)", "input:Total Fwd Packets": "Forward packets"}
    table(filtered[columns].head(1000), height=350, column_config={c: st.column_config.Column(names.get(c, c.removeprefix("input:"))) for c in columns})
    st.caption(f"{len(filtered):,} matching records; showing at most 1,000. All source columns are included in the CSV exports.")
    left, right = st.columns(2)
    left.download_button("Download all predictions", prediction_csv(output), file_name=f"netsentinels_{model}_predictions.csv", mime="text/csv", on_click="ignore", key="download_all")
    right.download_button("Download filtered records", prediction_csv(filtered), file_name=f"netsentinels_{model}_filtered.csv", mime="text/csv", on_click="ignore", key="download_filtered")


def model_comparison():
    page_intro("Model Comparison", "Standard experiment · identical 40,003 test records · frozen validation-selected settings", "Compare detectors")
    frame = read(COMPARISON + "model_comparison.csv")
    st.write("Validation-selected model: **" + MODELS[selection()] + "**")
    comparison_table(frame)
    st.caption("Rates shown as percentages. AP = average precision. Inference times are saved measurements on this workstation; they are not current upload timings. Missing values are left unavailable.")
    left, right = st.columns(2)
    with left:
        st.image(saved_chart("grouped", frame, "Standard test precision, recall and F1", ["precision", "recall", "f1_score"]), width="stretch")
    with right:
        st.image(saved_chart("bar", ([SHORT[m] for m in frame.model], frame.false_positive_rate.to_list()), "Standard test false positive rate", "False positive rate (fraction)"), width="stretch")
    left, right = st.columns(2)
    for kind, container, filename, title in [("roc", left, "roc_curve_data.csv", "Combined ROC curves"), ("pr", right, "precision_recall_curve_data.csv", "Combined precision-recall curves")]:
        curves = {m: read(result_dir(m).relative_to(ROOT).as_posix() + "/" + filename) for m in frame.model}
        with container:
            st.image(saved_chart(kind, curves, title), width="stretch")
    model = st.selectbox("Detailed model results", list(MODELS), index=list(MODELS).index(selection()), format_func=MODELS.get, key="detail_model")
    root = result_dir(model).relative_to(ROOT).as_posix()
    left, right = st.columns(2)
    with left:
        original_image(root + "/confusion_matrix.png", "Original 300-DPI standard test confusion matrix")
    with right:
        st.write(score_description(model))
        metrics_panel(read(root + "/metrics.json"))
        with st.expander("Saved operating parameters"):
            st.json(read(root + "/hyperparameters.json"))
        table(read(root + "/classification_report.csv"))


def hybrid_analysis():
    page_intro("Hybrid Analysis", "Three frozen configurations · standard and held-out protocols reported separately", "Fusion experiments")
    rows = []
    for model, components in HYBRIDS.items():
        cfg = read(f"results/hybrid/{model}/hyperparameters.json")
        rows.append({"Model": SHORT[model], "Components": " + ".join(MODELS[c] for c in components), "Strategy": cfg["strategy"], "Supervised weight": cfg.get("supervised_weight"), "Anomaly weight": cfg.get("anomaly_weight"), "Threshold": cfg["selected_threshold"]})
    table(pd.DataFrame(rows))
    st.subheader("Standard experiment")
    comparison = read(COMPARISON + "model_comparison.csv")
    comparison_table(comparison)
    strategies = read(COMPARISON + "fusion_strategy_comparison.csv")
    standard = strategies.loc[strategies.experiment.eq("standard")]
    st.subheader("OR, AND and weighted fusion")
    st.caption("All 15 standard candidates, including poorer configurations. Selection used validation only; test values are descriptive.")
    def fusion_table(frame):
        columns = {"model": "Model", "configuration_id": "Fusion", "selected": "Selected", "supervised_weight_test": "Sup. weight", "selected_threshold_test": "Threshold", "f1_score_validation": "Val. F1 %", "f1_score_test": "Test F1 %", "recall_test": "Recall %", "false_positive_rate_test": "FPR %"}
        view = frame[list(columns)].rename(columns=columns).copy()
        view["Model"] = view.Model.map(SHORT)
        for col in ("Val. F1 %", "Test F1 %", "Recall %", "FPR %"):
            view[col] *= 100
        table(view, column_config={c: st.column_config.NumberColumn(format="%.3f") for c in ("Val. F1 %", "Test F1 %", "Recall %", "FPR %")})
    fusion_table(standard)
    st.subheader("Held-out DDoS experiment")
    st.caption("DDoS excluded from training and validation. Separately fitted models evaluated on 48,427 records, including 10,530 DDoS flows. These are not the deployed standard models.")
    unseen = read(COMPARISON + "unseen_attack_comparison.csv")
    view = unseen[["model_display_name", "unseen_attack_records", "unseen_attacks_detected", "unseen_attacks_missed", "unseen_attack_recall", "known_attack_recall", "false_positive_rate"]].copy()
    for col in ["unseen_attack_recall", "known_attack_recall", "false_positive_rate"]:
        view[col] = view[col] * 100
    table(view.rename(columns={"model_display_name": "Model", "unseen_attack_records": "DDoS records", "unseen_attacks_detected": "Detected", "unseen_attacks_missed": "Missed", "unseen_attack_recall": "DDoS recall %", "known_attack_recall": "Known recall %", "false_positive_rate": "Benign FPR %"}), column_config={c: st.column_config.NumberColumn(format="%.3f") for c in ["DDoS recall %", "Known recall %", "Benign FPR %"]})
    left, right = st.columns(2)
    with left:
        st.image(saved_chart("bar", ([SHORT[m] for m in unseen.model], (unseen.unseen_attack_recall * 100).to_list()), "Held-out DDoS recall", "Recall (%)"), width="stretch")
    with right:
        st.image(saved_chart("tradeoff", unseen, "Held-out recall and false positive trade-off"), width="stretch")
    with st.expander("Held-out fusion candidates"):
        fusion_table(strategies.loc[strategies.experiment.eq("unseen_attack")])
    st.subheader("Saved research findings")
    findings = read(COMPARISON + "research_findings.md")
    st.markdown(findings.split("\n", 1)[1])


def dataset_insights():
    page_intro("Dataset Insights", "Source files, cleaning decisions and reproducible experimental splits", "Explore the dataset")
    summary = read("results/dataset/dataset_summary.json")
    st.caption(summary["source"])
    with st.container(border=True, key="dataset_counts"):
        for col, label, value in zip(st.columns(4), ["Original records", "Eligible unique", "Research sample", "Model features"], [summary["original_records"], summary["eligible_unique_records"], summary["sampled_records"], 69]):
            col.metric(label, f"{value:,}")
    st.caption("Eligible unique records follow conflict and duplicate removal. A category-aware 200,000-record sample is used for the experiments; it changes class proportions.")
    st.subheader("Included source files")
    table(pd.DataFrame(summary["files"])[["file", "records", "benign_records", "malicious_records", "numeric_feature_count"]].rename(columns={"file": "Source file", "records": "Records", "benign_records": "Benign", "malicious_records": "Malicious", "numeric_feature_count": "Features"}))
    st.subheader("Experiment splits")
    split_rows = [{"Experiment": name, "Split": split, "Records": count}
                  for name, experiment in summary["experiments"].items()
                  for split, count in experiment["final_sizes"].items()]
    table(pd.DataFrame(split_rows))
    with st.expander("Category counts within each split"):
        table(read("results/dataset/split_summary.csv"))
    st.subheader("Cleaning and category distribution")
    table(read("results/dataset/data_cleaning_summary.csv"))
    left, right = st.columns(2)
    with left:
        original_image("results/dataset/figures/06_preprocessing_record_counts.png", "Saved Phase 2 record counts; original 300-DPI image")
    with right:
        table(read("results/dataset/eda_category_distribution.csv"), height=400)
        original_image("results/dataset/figures/01_benign_vs_malicious.png", "Original and sampled class distributions")
    st.subheader("Selected feature information")
    schema = read("results/dataset/standard_feature_schema.json")
    st.write("78 source numeric features; 77 after removing the redundant header-length alias; 69 retained by training-only feature selection.")
    table(pd.DataFrame({"Input feature": schema["input_features"], "Retained": [f in schema["output_features"] for f in schema["input_features"]]}), height=300)
    with st.expander("Removed features and cleaning statistics"):
        st.json(schema["removed_features"])
        st.write({k: summary[k] for k in ["missing_values", "invalid_nonnumeric_values", "positive_infinity_values", "conflicting_records_removed", "nonconflicting_duplicate_records_removed"]})


PAGES = {"Overview": overview, "Traffic Analysis": traffic, "Model Comparison": model_comparison, "Hybrid Analysis": hybrid_analysis, "Dataset Insights": dataset_insights}
