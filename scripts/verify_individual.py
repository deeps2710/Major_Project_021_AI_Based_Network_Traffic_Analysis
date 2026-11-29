"""Verify persisted individual experiments against predictions and fixed split IDs."""

import argparse
import json
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from PIL import Image
from threadpoolctl import threadpool_limits

from src.paths import ROOT
from src.evaluation.experiment_data import StandardData, file_hash, ids_hash
from src.evaluation.metrics import binary_metrics, select_threshold
from src.models.individual import MODELS

METRICS = ("accuracy", "precision", "recall", "f1_score", "specificity", "balanced_accuracy", "roc_auc", "average_precision",
           "false_positive_rate", "false_negative_rate", "true_positives", "true_negatives", "false_positives", "false_negatives")


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", choices=(*MODELS, "all"), default="all")
    parser.add_argument("--experiment", choices=("standard", "unseen_attack"), default="standard")
    parser.add_argument("--output", type=Path, help="Write a separate audit without replacing historical verification")
    parser.add_argument("--all-scores", action="store_true", help="Independently score every test row instead of a fixed subset")
    args = parser.parse_args()
    names = MODELS if args.model == "all" else (args.model,)
    data = StandardData(args.experiment)
    result_root = "results/individual" if args.experiment == "standard" else "results/unseen_attack/individual"
    model_root = "models/individual" if args.experiment == "standard" else "models/unseen_attack/individual"
    results = {}
    for name in names:
        directory = ROOT / result_root / name
        complete = json.loads((directory / "completion.json").read_text())
        for artifact in complete["artifacts"]:
            path = ROOT / artifact["path"]
            assert path.stat().st_size == artifact["bytes"] and file_hash(path) == artifact["sha256"], artifact["path"]
        metrics = json.loads((directory / "metrics.json").read_text())
        validation_metrics = json.loads((directory / "validation_metrics.json").read_text())
        frozen = json.loads((directory / "frozen_threshold.json").read_text())
        parameters = json.loads((directory / "hyperparameters.json").read_text())
        state = json.loads((directory / "training_state.json").read_text())
        provenance = json.loads((directory / "provenance.json").read_text())
        assert frozen["frozen_before_test_scoring"]
        assert frozen["frozen_at_utc"] < provenance["completed_at_utc"]
        assert frozen["selected_threshold"] == metrics["selected_threshold"]
        assert provenance["data_artifact_sha256"] == data.artifact_hashes
        train_meta = data.metadata.iloc[data.indices["train"]]
        fit_meta = train_meta[train_meta.binary_label == 0] if name in ("isolation_forest", "autoencoder") else train_meta
        assert ids_hash(fit_meta.record_id) == state["fitted_record_ids_sha256"] == metrics["fitted_record_ids_sha256"]
        assert len(fit_meta) == metrics["num_training_records"]
        frames = {}
        for split in ("validation", "test"):
            frame = pd.read_csv(directory / f"{split}_predictions.csv", float_precision="round_trip")
            frames[split] = frame
            expected = data.metadata.iloc[data.indices[split]].reset_index(drop=True)
            assert frame.record_id.tolist() == expected.record_id.tolist()
            assert frame.record_id.is_unique
            assert frame.original_attack_category.tolist() == expected.original_label.tolist()
            assert np.array_equal(frame.actual_binary_label, expected.binary_label)
            assert np.array_equal(frame.predicted_binary_label, frame.model_score >= metrics["selected_threshold"])
            recomputed = binary_metrics(frame.actual_binary_label, frame.model_score, metrics["selected_threshold"])
            reported = metrics if split == "test" else validation_metrics["optimized"]
            for key in METRICS:
                assert np.isclose(recomputed[key], reported[key], rtol=0, atol=1e-12), (name, split, key)
            ref = binary_metrics(frame.actual_binary_label, frame.model_score, metrics["reference_threshold"])
            expected_ref = metrics["reference_metrics"] if split == "test" else validation_metrics["reference"]
            for key in METRICS:
                assert np.isclose(ref[key], expected_ref[key], rtol=0, atol=1e-12)
        chosen, _ = select_threshold(frames["validation"].actual_binary_label, frames["validation"].model_score,
                                     metrics["reference_threshold"], name in ("random_forest", "xgboost"))
        assert chosen == metrics["selected_threshold"], "Threshold is not the validation-only optimum"
        assert metrics["test_record_ids_sha256"] == data.split_hashes["test"]
        assert metrics["inference_time_seconds"] == float(np.median(metrics["inference_repetition_seconds"]))
        assert metrics["training_time_seconds"] > 0 and metrics["inference_time_seconds"] > 0
        assert np.isclose(metrics["inference_throughput_records_per_second"], len(frames["test"]) / metrics["inference_time_seconds"])
        # Independently score the full test set or a fixed subset; no fitting.
        model = joblib.load(ROOT / model_root / name / "model.joblib")
        values, _, _, _ = data.split("test", scaled=name == "autoencoder")
        positions = np.arange(len(values)) if args.all_scores else np.linspace(0, len(values) - 1, 257, dtype=int)
        with threadpool_limits(limits=4):
            if name == "isolation_forest":
                actual = -model.score_samples(values[positions])
            elif name == "autoencoder":
                actual = ((model.predict(values[positions]) - values[positions]) ** 2).mean(axis=1)
            else:
                actual = model.predict_proba(values[positions])[:, int(np.flatnonzero(model.classes_ == 1)[0])]
        assert np.allclose(actual, frames["test"].model_score.iloc[positions], rtol=1e-9, atol=1e-10)
        if name == "autoencoder":
            history = pd.read_csv(directory / "training_history.csv", float_precision="round_trip")
            assert len(history) == metrics["epochs_completed"] <= 20
            best = history[history.epoch == metrics["best_epoch"]].iloc[0]
            assert best.benign_validation_mse <= history.benign_validation_mse.min() + parameters["min_delta"]
            assert state["early_stopping_validation_records"] == int((data.metadata.iloc[data.indices["validation"]].binary_label == 0).sum())
        figures = list(directory.glob("*.png"))
        for path in figures:
            with Image.open(path) as image:
                assert all(abs(d - 300) < .1 for d in image.info["dpi"])
        results[name] = {"passed": True, "test_records": len(frames["test"]), "test_ids_sha256": data.split_hashes["test"],
                         "predictions_and_all_metrics_recomputed": True, "threshold_selection_recomputed_from_validation_only": True,
                         "fit_population_verified": True, "model_scores_independently_checked": True,
                         "independently_scored_test_records": len(positions),
                         "saved_artifact_hashes_verified": True, "figures_300_dpi": len(figures)}
        print(f"PASS {name}: saved hashes, identical test IDs, metrics, validation threshold, fit population, model scoring, and {len(figures)} figures.", flush=True)
    if args.model == "all":
        assert len({row["test_ids_sha256"] for row in results.values()}) == 1
        (ROOT / "results/comparison").mkdir(exist_ok=True)
        destination = "results/comparison/phase3_verification.json" if args.experiment == "standard" else "results/unseen_attack/individual_verification.json"
        destination = args.output or ROOT / destination
        destination.parent.mkdir(parents=True, exist_ok=True)
        if args.output and destination.exists():
            raise FileExistsError("Audit output already exists; choose a new destination")
        destination.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
