"""Export dashboard research charts from saved tables only; never load or fit models."""
import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from dashboard.charts import SHORT, chart
from src.inference import result_dir
from src.paths import ROOT


def export(output, sample_predictions=None):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    comparison_root = ROOT / "results/comparison/phase4"
    summary = json.loads((ROOT / "results/dataset/dataset_summary.json").read_text())
    comparison = pd.read_csv(comparison_root / "model_comparison.csv")
    unseen = pd.read_csv(comparison_root / "unseen_attack_comparison.csv")
    counts = {k: v for k, v in summary["original_category_counts"].items() if k != "BENIGN"}
    counts = dict(sorted(counts.items(), key=lambda item: item[1], reverse=True))
    specs = {
        "01_original_classes": ("bar", (["Benign", "Malicious"], [summary["original_benign_records"], summary["original_malicious_records"]]), "Original dataset class distribution", None),
        "02_original_attack_categories": ("bar", (list(counts), list(counts.values())), "Original attack categories", None),
        "03_standard_performance": ("grouped", comparison, "Standard test precision, recall and F1", ["precision", "recall", "f1_score"]),
        "04_standard_fpr": ("bar", ([SHORT[m] for m in comparison.model], comparison.false_positive_rate.to_list()), "Standard test false positive rate", "False positive rate (fraction)"),
        "05_standard_roc": ("roc", {m: pd.read_csv(result_dir(m) / "roc_curve_data.csv") for m in comparison.model}, "Combined ROC curves", None),
        "06_standard_pr": ("pr", {m: pd.read_csv(result_dir(m) / "precision_recall_curve_data.csv") for m in comparison.model}, "Combined precision-recall curves", None),
        "07_heldout_recall": ("bar", ([SHORT[m] for m in unseen.model], (unseen.unseen_attack_recall * 100).to_list()), "Held-out DDoS recall", "Recall (%)"),
        "08_heldout_tradeoff": ("tradeoff", unseen, "Held-out recall and false positive trade-off", None),
    }
    for name, args in specs.items():
        (output / (name + ".png")).write_bytes(chart(*args))
    sources = [ROOT / "results/dataset/dataset_summary.json", comparison_root / "model_comparison.csv", comparison_root / "unseen_attack_comparison.csv"]
    sources += [result_dir(m) / f for m in comparison.model for f in ["roc_curve_data.csv", "precision_recall_curve_data.csv"]]
    if sample_predictions is not None:
        sample_predictions = Path(sample_predictions).resolve()
        sample = pd.read_csv(sample_predictions)
        malicious = int(sample.predicted_binary_label.sum())
        (output / "09_sample_prediction_distribution.png").write_bytes(chart("bar", (["Benign", "Malicious"], [len(sample) - malicious, malicious]), "Sample prediction distribution"))
        (output / "10_sample_score_distribution.png").write_bytes(chart("hist", (sample.model_score.to_numpy(), float(sample.threshold.iloc[0])), "Sample weighted fusion scores"))
        sources.append(sample_predictions)
    provenance = {p.relative_to(ROOT).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}
    (output / "source_manifest.json").write_text(json.dumps({"dpi": 300, "source_sha256": provenance, "renderer": "dashboard/charts.py", "training_required": False}, indent=2) + "\n")
    return sorted(p.name for p in output.glob("*.png"))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "results/dashboard/exports" / datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ"))
    parser.add_argument("--sample-predictions", type=Path, help="Saved compact xgb_if demo predictions; defaults to the latest successful Phase 5 verification")
    args = parser.parse_args()
    if args.sample_predictions is None and (ROOT / "results/dashboard/phase5/LATEST.json").is_file():
        latest = json.loads((ROOT / "results/dashboard/phase5/LATEST.json").read_text())["run"]
        args.sample_predictions = ROOT / latest / "sample_predictions/xgb_if.csv"
    print("Exported:", ", ".join(export(args.output, args.sample_predictions)))
    print("Directory:", args.output)
