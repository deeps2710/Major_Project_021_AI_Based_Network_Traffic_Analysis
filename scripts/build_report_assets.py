"""Build traceable report tables, copy original figures and draw the implemented workflows."""
import argparse
import hashlib
import json
import os
from pathlib import Path

import pandas as pd
from matplotlib.figure import Figure
from matplotlib.patches import Rectangle, FancyArrowPatch
from PIL import Image

from src.paths import ROOT
from src.models.individual import DISPLAY as INDIVIDUALS
from src.models.hybrid import DISPLAY as HYBRIDS

RATE_COLUMNS = {"accuracy", "precision", "recall", "f1_score", "roc_auc", "average_precision", "false_positive_rate", "false_negative_rate", "validation_f1_score", "validation_false_positive_rate", "validation_recall", "unseen_attack_recall", "known_attack_recall", "overall_precision", "overall_recall", "overall_f1_score"}
METRICS = ["accuracy", "precision", "recall", "f1_score", "roc_auc", "average_precision", "false_positive_rate", "false_negative_rate", "selected_threshold", "inference_time_seconds"]


def source_hash(path):
    """Git normalizes tracked text line endings; keep source hashes portable."""
    data = path.read_bytes()
    if path.suffix in {".json", ".csv", ".py"}:
        data = data.replace(b"\r\n", b"\n")
    return hashlib.sha256(data).hexdigest()


def markdown(frame):
    def value(v, col):
        if pd.isna(v):
            return "Unavailable"
        if isinstance(v, float):
            return f"{v * 100:.4f}" if col in RATE_COLUMNS else f"{v:.6g}"
        return str(v).replace("|", "\\|").replace("\n", " ")
    headers = [c.replace("_", " ") + (" (%)" if c in RATE_COLUMNS else "") for c in frame.columns]
    return "\n".join(["| " + " | ".join(headers) + " |", "| " + " | ".join(["---"] * len(headers)) + " |", *["| " + " | ".join(value(v, c) for c, v in row.items()) + " |" for row in frame.to_dict("records")]]) + "\n"


def immutable_write(path, content):
    data = content.encode("utf-8") if isinstance(content, str) else content
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists() and path.read_bytes() != data:
        raise FileExistsError(f"Preserve existing output; choose another --output: {path.relative_to(ROOT)}")
    if not path.exists():
        path.write_bytes(data)


def diagram(kind, path):
    fig = Figure(figsize=(12, 7.5), facecolor="white")
    ax = fig.subplots()
    ax.set(xlim=(0, 14), ylim=(0, 9))
    ax.axis("off")
    def box(x, y, w, h, title, detail=""):
        ax.add_patch(Rectangle((x, y), w, h, facecolor="#F3F5F7", edgecolor="#374151", linewidth=1.2))
        ax.text(x + w / 2, y + h * .66, title, ha="center", va="center", fontsize=11, fontweight="bold", color="#17212B")
        ax.text(x + w / 2, y + h * .30, detail, ha="center", va="center", fontsize=9.5, color="#374151", linespacing=1.4)
    def arrow(a, b):
        ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=13, color="#374151", linewidth=1.2))
    if kind == "architecture":
        ax.set_title("NetSentinels system architecture", fontsize=17, loc="left", pad=16)
        box(4, 7, 6, 1.3, "Trusted local artifacts", "Fitted standard preprocessor,\ncomponent models and frozen settings")
        box(.2, 4.1, 2.8, 1.5, "CSV input", "Upload or saved sample\n77 required flow features")
        box(3.8, 4.1, 2.8, 1.5, "Preprocess", "Validate, select 69, impute\nScale Autoencoder inputs")
        box(7.4, 4.1, 2.8, 1.5, "Chosen detector", "Individual model or\ntwo hybrid components")
        box(11, 4.1, 2.8, 1.5, "Frozen decision", "Score and threshold\nBinary label: 0 / 1")
        for x in [3, 6.6, 10.2]:
            arrow((x, 4.85), (x + .8, 4.85))
        arrow((5.2, 7), (5.2, 5.6)); arrow((8.8, 7), (8.8, 5.6))
        box(.2, 1.1, 5.8, 1.6, "Saved research evidence", "Dataset summaries, standard / held-out metrics,\ncurves, confusion matrices and findings")
        box(7.4, 1.1, 6.4, 1.6, "Streamlit presentation", "Five pages; prediction counts, filters and CSV download\nOptional evaluation only when valid labels are supplied")
        arrow((6, 1.9), (7.4, 1.9)); arrow((12.4, 4.1), (12.4, 2.7))
        ax.text(.2, .3, "Local offline application. Uploaded data stays in session memory unless explicitly downloaded.", fontsize=10, color="#374151")
    elif kind == "preprocessing":
        ax.set_title("Dataset preparation and experimental workflow", fontsize=17, loc="left", pad=16)
        box(.3, 6.9, 3.7, 1.5, "Eight CICIDS2017 CSVs", "2,830,743 source records\n78 numeric source features")
        box(5.1, 6.9, 3.7, 1.5, "Normalize and deduplicate", "Remove conflicts / duplicates\n2,520,966 eligible unique rows")
        box(9.9, 6.9, 3.7, 1.5, "Deterministic sample", "200,000 rows; 15 categories\n77 candidate features; seed 42")
        arrow((4, 7.65), (5.1, 7.65)); arrow((8.8, 7.65), (9.9, 7.65))
        box(.3, 3.9, 6.1, 1.6, "Standard split", "Train 120,000 / validation 39,997 / test 40,003\nTrain-only selection, median imputation and scaling")
        box(7.5, 3.9, 6.1, 1.6, "Held-out DDoS protocol", "Train 113,682 / validation 37,891 / test 48,427\nDDoS only in test; separately fitted preprocessing")
        arrow((10.6, 6.9), (10.6, 5.5)); arrow((9.9, 6.9), (4.8, 5.5))
        box(.3, .8, 3.7, 1.7, "Train four detectors", "Supervised: labeled training\nIF / AE: benign training only")
        box(5.1, .8, 3.7, 1.7, "Calibrate on validation", "Individual thresholds / fusion\nFreeze final configuration")
        box(9.9, .8, 3.7, 1.7, "Evaluate locked tests", "Save predictions, metrics,\nlogs, histories and 300-DPI PNGs")
        arrow((3.3, 3.9), (2.15, 2.5)); arrow((9, 3.9), (3.6, 2.5))
        arrow((4, 1.65), (5.1, 1.65)); arrow((8.8, 1.65), (9.9, 1.65))
        ax.text(.3, .15, "The two protocols are separate withholding experiments from one source pool, not independent external datasets.", fontsize=9)
    elif kind == "hybrid":
        ax.set_title("Hybrid intrusion detection workflow", fontsize=17, loc="left", pad=16)
        box(.3, 6.7, 4, 1.6, "Validation component scores", "RF / XGBoost with IF or AE\nNo test scores used for selection")
        box(5, 6.7, 4, 1.6, "Candidate calibration", "OR, AND; weighted 0.25 / 0.50 / 0.75\nValidation normalization + thresholds")
        box(9.7, 6.7, 4, 1.6, "Freeze configuration", "Rank F1, FPR, recall, fixed tie-break\nKeep every candidate's evidence")
        arrow((4.3, 7.5), (5, 7.5)); arrow((9, 7.5), (9.7, 7.5))
        box(.3, 3.5, 4, 1.5, "Compatible new CSV", "Standard fitted preprocessing\nSupervised + anomaly scores")
        box(5, 3.5, 4, 1.5, "Saved fusion rule", "Apply fixed normalization,\nweights and decision threshold")
        box(9.7, 3.5, 4, 1.5, "Binary inference", "Benign or malicious, plus score\nNo inferred attack-category label")
        arrow((4.3, 4.25), (5, 4.25)); arrow((9, 4.25), (9.7, 4.25)); arrow((11.7, 6.7), (8.4, 5))
        box(.3, .7, 13.4, 1.5, "Selected standard configuration: XGBoost + Isolation Forest", "score = 0.75 × XGBoost probability + 0.25 × clipped validation-normalized IF anomaly score\nMalicious if score ≥ 0.55. This weighted score is not a calibrated probability.")
        arrow((7, 3.5), (7, 2.2))
    fig.savefig(path, dpi=300, bbox_inches="tight")
    fig.savefig(path.with_suffix(".svg"), bbox_inches="tight")
    svg = path.with_suffix(".svg")
    svg.write_bytes(("\n".join(line.rstrip() for line in svg.read_text(encoding="utf-8").splitlines()) + "\n").encode("utf-8"))


def build(destination):
    destination = Path(destination).resolve()
    tables, figures = destination / "tables", destination / "figures"
    if (destination / "ASSET_MANIFEST.json").exists():
        raise FileExistsError("Report package already exists. Choose a new --output for regeneration.")
    tables.mkdir(parents=True, exist_ok=True); figures.mkdir(parents=True, exist_ok=True)
    sources = {"scripts/build_report_assets.py", "src/inference.py", "src/models/hybrid.py", "src/preprocessing/dataset.py"}
    def read(relative):
        sources.add(relative)
        path = ROOT / relative
        return json.loads(path.read_text(encoding="utf-8")) if path.suffix == ".json" else pd.read_csv(path, float_precision="round_trip")
    summaries = []
    def table(name, frame, title, inputs, note=""):
        immutable_write(tables / (name + ".csv"), frame.to_csv(index=False, float_format="%.17g", lineterminator="\n"))
        relative_sources = [Path(os.path.relpath(ROOT / p, tables)).as_posix() for p in inputs]
        text = "# " + title + "\n\n" + note + "\n\n" + markdown(frame) + "\nSources: " + ", ".join(f"[{Path(p).name}]({p})" for p in relative_sources) + ".\n\nCSV retains original fractional rates; Markdown percentage columns are labeled explicitly.\n"
        immutable_write(tables / (name + ".md"), text)
        summaries.append({"id": name, "title": title, "csv": "tables/" + name + ".csv", "markdown": "tables/" + name + ".md", "source_files": inputs})
    summary_source = "results/dataset/dataset_summary.json"
    summary = read(summary_source)
    count_rows = [
        {"stage": "Original", "records": summary["original_records"], "benign": summary["original_benign_records"], "malicious": summary["original_malicious_records"], "numeric_features": summary["original_feature_count"]},
        {"stage": "Eligible unique", "records": summary["eligible_unique_records"], "benign": summary["eligible_category_counts"]["BENIGN"], "malicious": summary["eligible_unique_records"] - summary["eligible_category_counts"]["BENIGN"], "numeric_features": summary["candidate_feature_count"]},
        {"stage": "Research sample", "records": summary["sampled_records"], "benign": summary["sampled_category_counts"]["BENIGN"], "malicious": summary["sampled_records"] - summary["sampled_category_counts"]["BENIGN"], "numeric_features": summary["candidate_feature_count"]}]
    table("01_dataset_summary", pd.DataFrame(count_rows), "Dataset summary", [summary_source], "Both protocols retain 69 model features after training-only feature selection.")
    for name, file, title in [("02_attack_categories", "dataset_distribution.csv", "Attack category distribution"), ("03_data_cleaning", "data_cleaning_summary.csv", "Data cleaning accounting")]:
        src = "results/dataset/" + file
        table(name, read(src), title, [src])
    split = read("results/dataset/split_summary.csv")
    table("04_dataset_splits", split.groupby(["experiment", "split"], sort=False).records.sum().reset_index(), "Experimental split sizes", ["results/dataset/split_summary.csv"], "Held-out DDoS occurs only in the held-out test split. Standard and held-out protocols share a source pool.")
    hyper, hyper_sources = [], []
    for experiment in ["standard", "unseen_attack"]:
        for group, names in [("individual", INDIVIDUALS), ("hybrid", HYBRIDS)]:
            for model in names:
                src = f"results/{'' if experiment == 'standard' else 'unseen_attack/'}{group}/{model}/hyperparameters.json"
                config = read(src); hyper_sources.append(src)
                for key, value in config.items():
                    hyper.append({"experiment": experiment, "model": model, "parameter": key, "value": json.dumps(value, ensure_ascii=False)})
    table("05_model_hyperparameters", pd.DataFrame(hyper), "Executed model and hybrid configurations", hyper_sources, "Parameters describe saved fits/configurations; nested normalization values are JSON.")
    comp_src = "results/comparison/phase4/model_comparison.csv"
    comp = read(comp_src)
    for name, ids, title in [("06_individual_results", INDIVIDUALS, "Four individual standard-test results"), ("07_hybrid_results", HYBRIDS, "Three selected hybrid standard-test results"), ("09_seven_model_comparison", {**INDIVIDUALS, **HYBRIDS}, "Seven-model standard-test comparison")]:
        table(name, comp.loc[comp.model.isin(ids), ["model", "model_display_name", *METRICS]], title, [comp_src], "Same 40,003 test records. Settings were frozen on validation; timing is machine-specific.")
    for name, file, title in [("08_fusion_comparison", "fusion_strategy_comparison.csv", "All fusion candidates in both protocols"), ("10_attack_wise_detection", "attack_wise_performance.csv", "Attack-category detection and benign false positives"), ("11_heldout_results", "unseen_attack_comparison.csv", "Held-out DDoS experiment"), ("14_hybrid_advantages", "hybrid_advantage_analysis.csv", "Measured hybrid changes against supervised baselines")]:
        src = "results/comparison/phase4/" + file
        table(name, read(src), title, [src], "Unlabeled fractional rates remain fractions unless the column explicitly states percent; changes are signed, not evidence of significance.")
    sel_src = "results/comparison/phase4/final_model_selection.json"
    selection = read(sel_src)
    candidates = pd.DataFrame(selection["candidates"])
    candidates["final_recommended"] = candidates.model.eq(selection["final_recommended_model"])
    for key in ["best_supervised_model", "best_unsupervised_model", "best_hybrid_model"]:
        candidates[key] = candidates.model.eq(selection[key])
    table("12_final_selection", candidates, "Validation-only final model selection", [sel_src], selection["selection_basis"])
    costs = ["model", "training_time_seconds", "reused_component_training_time_seconds", "fusion_configuration_time_seconds", "total_component_fit_plus_configuration_seconds", "inference_time_seconds", "inference_throughput_records_per_second"]
    table("13_computational_cost", comp[costs], "Computational cost accounting", [comp_src], "Reused component costs are not additional retraining. Individual timing: median of three warmed full-test scoring passes, excluding preprocessing/loading/I/O. Hybrid timing includes both component scorers and fusion; timing sessions differ.")
    figure_map = {"dataset_class_distribution": "results/dataset/figures/01_benign_vs_malicious.png", "dataset_attack_categories": "results/dataset/figures/02_attack_categories.png", "feature_correlation": "results/dataset/figures/04_feature_correlation.png", "preprocessing_counts": "results/dataset/figures/06_preprocessing_record_counts.png", "autoencoder_training_validation_loss": "results/individual/autoencoder/training_validation_loss.png", "isolation_forest_anomaly_distribution": "results/individual/isolation_forest/anomaly_score_distribution.png", "autoencoder_reconstruction_distribution": "results/individual/autoencoder/reconstruction_error_distribution.png"}
    for group, names in [("individual", INDIVIDUALS), ("hybrid", HYBRIDS)]:
        for model in names:
            figure_map[f"standard_{model}_confusion_matrix"] = f"results/{group}/{model}/confusion_matrix.png"
    for model in HYBRIDS:
        figure_map[f"standard_{model}_fusion_comparison"] = f"results/hybrid/{model}/fusion_strategy_comparison.png"
    for name in ["accuracy_comparison", "precision_recall_f1_comparison", "combined_roc_curves", "combined_precision_recall_curves", "false_positive_rate_comparison", "false_negative_rate_comparison", "inference_time_comparison", "unseen_attack_recall_comparison", "known_vs_unseen_recall", "unseen_recall_vs_false_positive_rate"]:
        figure_map[name] = f"results/comparison/phase4/figures/{name}.png"
    figure_records = []
    for name, src in figure_map.items():
        source, dest = ROOT / src, figures / f"{name}.png"
        sources.add(src)
        immutable_write(dest, source.read_bytes())
        with Image.open(dest) as img:
            assert all(abs(d - 300) < .1 for d in img.info["dpi"]), src
        figure_records.append({"figure": dest.name, "source": src, "sha256": hashlib.sha256(dest.read_bytes()).hexdigest(), "dpi": 300})
    for kind in ["architecture", "preprocessing", "hybrid"]:
        path = figures / f"system_{kind}.png"
        if path.exists():
            raise FileExistsError(path)
        diagram(kind, path)
        figure_records.append({"figure": path.name, "source": "scripts/build_report_assets.py", "sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "dpi": 300})
    manifest = {"tables": summaries, "figures": figure_records, "source_sha256": {p: source_hash(ROOT / p) for p in sorted(sources)}, "source_hash_convention": "JSON/CSV/Python: SHA-256 after CRLF-to-LF normalization, matching Git text checkout; PNG: exact bytes. Original experiment files are unchanged.", "training_performed": False, "diagrams": "Based on implemented local code; source in scripts/build_report_assets.py"}
    immutable_write(destination / "ASSET_MANIFEST.json", json.dumps(manifest, indent=2) + "\n")
    index = "# Research assets\n\nTables are generated from actual saved experimental outputs. CSV preserves raw fractional rates; Markdown explicitly labels percentage conversions. Figures are original 300-DPI PNGs, not screenshots. Existing experiment files remain unchanged.\n\n## Tables\n\n"
    index += "\n".join(f"- [{r['title']}]({r['markdown']}) · [CSV]({r['csv']})" for r in sorted(summaries, key=lambda r: r['id']))
    index += "\n\n## Original figures and system diagrams\n\n" + "\n".join(f"- [{r['figure']}](figures/{r['figure']}) — source: `{r['source']}`" for r in figure_records)
    index += "\n\nInsert graphs and diagrams directly in the report. Diagram SVG copies are included. Use [SCREENSHOT_GUIDE.md](SCREENSHOT_GUIDE.md) only for implementation/terminal/dashboard captures. The manifest records source paths and SHA-256 hashes: JSON/CSV/Python sources use CRLF-to-LF normalization for Git checkout portability; PNG hashes use exact bytes. Original experiment files are unchanged. Regenerate a separate package without fitting models: `python -m scripts.build_report_assets --output tmp/report_assets_regenerated`.\n"
    immutable_write(destination / "README.md", index)
    print(f"Built {len(summaries)} CSV/Markdown table pairs and {len(figure_records)} original PNG figures/diagrams.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "report_assets")
    build(parser.parse_args().output)
