"""Persistent Phase 4 evidence, with explicit completion and immutable run checks."""
import json
import re
from datetime import datetime, timezone

import numpy as np
import pandas as pd
from sklearn.metrics import classification_report, precision_recall_curve, roc_curve

from src.paths import ROOT
from src.evaluation.experiment_data import file_hash


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def csv(frame, path):
    frame.to_csv(path, index=False, float_format="%.17g", lineterminator="\n")


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def log(directory, message):
    directory.mkdir(parents=True, exist_ok=True)
    line = f"{datetime.now(timezone.utc).isoformat()} {message}"
    print(line, flush=True)
    with (directory / "evaluation_log.txt").open("a", encoding="utf-8") as handle:
        handle.write(line + "\n")


def individual_dir(experiment, name):
    return ROOT / ("results/individual" if experiment == "standard" else "results/unseen_attack/individual") / name


def hybrid_dir(experiment, name):
    return ROOT / ("results/hybrid" if experiment == "standard" else "results/unseen_attack/hybrid") / name


def check_completion(directory):
    path = directory / "completion.json"
    if not path.exists():
        return False
    for artifact in read_json(path)["artifacts"]:
        target = ROOT / artifact["path"]
        if not target.exists() or file_hash(target) != artifact["sha256"]:
            raise ValueError(f"Saved experiment artifact changed: {target}")
    return True


def complete(directory, **metadata):
    files = sorted(p for p in directory.rglob("*") if p.is_file() and p.name != "completion.json")
    write_json(directory / "completion.json", {**metadata, "artifacts": [
        {"path": p.relative_to(ROOT).as_posix(), "bytes": p.stat().st_size, "sha256": file_hash(p)} for p in files]})
    update_progress()


def save_predictions(directory, split, frame, scores, threshold):
    output = frame[["record_id", "actual_binary_label", "original_attack_category", "attack_category"]].copy()
    output["predicted_binary_label"] = (scores >= threshold).astype(np.int8)
    output["model_score"] = scores
    csv(output, directory / f"{split}_predictions.csv")


def reports(directory, labels, scores, threshold):
    predicted = scores >= threshold
    report = classification_report(labels, predicted, labels=[0, 1], target_names=["BENIGN", "ATTACK"], zero_division=0, output_dict=True)
    csv(pd.DataFrame([{"class_or_average": k, **v} for k, v in report.items() if isinstance(v, dict)]), directory / "classification_report.csv")
    (directory / "classification_report.txt").write_text(classification_report(labels, predicted, labels=[0, 1],
        target_names=["BENIGN", "ATTACK"], digits=6, zero_division=0), encoding="utf-8")
    fpr, tpr, thresholds = roc_curve(labels, scores)
    csv(pd.DataFrame({"false_positive_rate": fpr, "true_positive_rate": tpr, "threshold": thresholds}), directory / "roc_curve_data.csv")
    precision, recall, thresholds = precision_recall_curve(labels, scores)
    csv(pd.DataFrame({"precision": precision, "recall": recall, "threshold": np.r_[thresholds, np.nan]}), directory / "precision_recall_curve_data.csv")


def update_progress():
    rows = []
    for experiment, subdir in (("standard", "hybrid"), ("unseen_attack", "individual"), ("unseen_attack", "hybrid")):
        base = ROOT / (f"results/{subdir}" if experiment == "standard" else f"results/unseen_attack/{subdir}")
        for path in sorted(base.glob("*/completion.json")):
            metrics = read_json(path.parent / "metrics.json")
            rows.append(f"| {experiment} | {metrics['model_display_name']} | Completed | {metrics['f1_score']:.2%} | {metrics['false_positive_rate']:.3%} |")
    section = '\n'.join(["<!-- PHASE4_RESULTS_START -->", "## Phase 4 persisted experiments", "",
        "Rows appear after outputs are saved; standard Phase 3 evidence is preserved separately.", "",
        "| Experiment | Model | Status | Test F1 | Test FPR |", "| --- | --- | --- | ---: | ---: |", *rows,
        "", "Full configuration and prediction evidence is in each experiment directory. Only validation selects operating settings.",
        "<!-- PHASE4_RESULTS_END -->", ""])
    for name in ("PROJECT_PROGRESS.md", "EXPERIMENT_INDEX.md"):
        path = ROOT / name
        old = path.read_text(encoding="utf-8")
        pattern = r"<!-- PHASE4_RESULTS_START -->.*?<!-- PHASE4_RESULTS_END -->\n?"
        new = re.sub(pattern, lambda _: section, old, flags=re.S) if "PHASE4_RESULTS_START" in old else old.rstrip() + "\n\n" + section
        path.write_text(new, encoding="utf-8")
