"""Train/evaluate one standard-split detector at a time, persisting each result.

Examples: python -m scripts.train_individual --model random_forest
          python -m scripts.train_individual --model all
          python -m scripts.train_individual --model autoencoder --regenerate-figures
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import json
import platform
import re
import subprocess
import sys
from datetime import datetime, timezone
from time import perf_counter

import joblib
import numpy as np
import pandas as pd
from sklearn.metrics import classification_report, precision_recall_curve, roc_curve
from threadpoolctl import threadpool_limits

from src.paths import ROOT
from src.evaluation.experiment_data import StandardData, file_hash, ids_hash
from src.evaluation.metrics import binary_metrics, select_threshold
from src.evaluation.individual_plots import generate_model_figures
from src.models.autoencoder import train_autoencoder
from src.models.individual import MODELS, DISPLAY, build_model, configuration, threat_scores

TIMING = "CPU workers capped at 4. Training-phase wall time includes fitting, early-stopping/loss monitoring and any in-training checkpoint/history exports; excludes preprocessing and final common joblib serialization. XGBoost includes its native checkpoint export; Autoencoder includes epoch checkpoints. Inference: 1024-record untimed warm-up then median of three full-test scoring passes; excludes preprocessing, loading, thresholding, I/O and plots."
THRESHOLD_RULE = "Validation F1 maximum; ties: lower false-positive rate, higher attack recall, then lower threshold. All predictions use score >= threshold. At most 73 candidates."


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def save_csv(frame, path):
    frame.to_csv(path, index=False, float_format="%.17g", lineterminator="\n")


def update_progress(experiment="standard"):
    if experiment != "standard":
        from src.evaluation.phase4_artifacts import update_progress as update_phase4
        update_phase4()
        return
    rows = []
    for name in MODELS:
        path = ROOT / "results/individual" / name / "metrics.json"
        done = path.parent / "completion.json"
        if path.exists() and done.exists():
            m = json.loads(path.read_text())
            rows.append(f"| {DISPLAY[name]} | Completed | {m['f1_score']:.2%} | {m['false_positive_rate']:.2%} | {m['selected_threshold']:.8g} | {m['training_time_seconds']:.2f} |")
        else:
            rows.append(f"| {DISPLAY[name]} | Pending | - | - | - | - |")
    section = "\n".join([
        "<!-- PHASE3_RESULTS_START -->", "## Phase 3 individual experiments", "",
        "Each row is updated only after that model's artifacts and figures are saved. No hybrid or dashboard work is included.", "",
        "| Model | Status | Test F1 | Test FPR | Validation-selected threshold | Fit seconds |",
        "| --- | --- | ---: | ---: | ---: | ---: |", *rows, "",
        "Results: `results/individual/<model>/`. Models and full per-record predictions remain local; compact metrics, curve data, figures and provenance are tracked.",
        "The standard 40,003 test record IDs are identical across models. IF/AE fit only benign training rows; validation labels calibrate their anomaly thresholds.",
        "<!-- PHASE3_RESULTS_END -->", "",
    ])
    for name in ("PROJECT_PROGRESS.md", "EXPERIMENT_INDEX.md"):
        path = ROOT / name
        text = path.read_text(encoding="utf-8")
        pattern = r"<!-- PHASE3_RESULTS_START -->.*?<!-- PHASE3_RESULTS_END -->\n?"
        text = re.sub(pattern, lambda _: section, text, flags=re.S) if "PHASE3_RESULTS_START" in text else text.rstrip() + "\n\n" + section
        path.write_text(text, encoding="utf-8")


def run_model(name, data, workers=4):
    experiment = data.experiment
    result_root = "results/individual" if experiment == "standard" else "results/unseen_attack/individual"
    fitted_root = "models/individual" if experiment == "standard" else "models/unseen_attack/individual"
    output = ROOT / result_root / name
    model_dir = ROOT / fitted_root / name
    output.mkdir(parents=True, exist_ok=True)
    model_dir.mkdir(parents=True, exist_ok=True)
    log_path = output / "training_log.txt"

    def log(message):
        line = f"{datetime.now(timezone.utc).isoformat()} {message}"
        print(line, flush=True)
        with log_path.open("a", encoding="utf-8") as handle:
            handle.write(line + "\n")

    scaled = name == "autoencoder"
    train_x, train_y, train_meta, train_prep_time = data.split("train", scaled)
    validation_x, validation_y, validation_meta, val_prep_time = data.split("validation", scaled)
    params = configuration(name, train_y, workers)
    if experiment != "standard":
        params = {k: v.replace("standard", "unseen_attack") if isinstance(v, str) else v for k, v in params.items()}
    if len(data.feature_names) != params["input_features"]:
        raise ValueError("Model configuration must match the verified input feature count")
    signature = hashlib.sha256(json.dumps({"model": name, "hyperparameters": params,
        "data": data.artifact_hashes, "threshold_protocol": THRESHOLD_RULE}, sort_keys=True).encode()).hexdigest()
    completed = output / "completion.json"
    model_path = model_dir / "model.joblib"
    if completed.exists():
        completion = json.loads(completed.read_text())
        if completion["signature"] != signature:
            raise ValueError("Completed experiment uses a different configuration; it will not be overwritten")
        for entry in completion["artifacts"]:
            if not (ROOT / entry["path"]).exists() or file_hash(ROOT / entry["path"]) != entry["sha256"]:
                raise ValueError(f"Completed artifact missing/changed: {entry['path']}; inspect before resuming")
        print(f"SKIP {DISPLAY[name]}: verified completed results; no retraining.", flush=True)
        return json.loads((output / "metrics.json").read_text())
    training_state_path = output / "training_state.json"
    benign_training = name in ("isolation_forest", "autoencoder")
    fit_mask = train_y == 0 if benign_training else np.ones(len(train_y), dtype=bool)
    fit_x, fit_y = train_x[fit_mask], train_y[fit_mask]
    fit_ids = train_meta.record_id.to_numpy()[fit_mask]
    write_json(output / "hyperparameters.json", params)
    log(f"START {DISPLAY[name]}: fit rows={len(fit_x):,}; validation={len(validation_y):,}; features={len(data.feature_names)}; seed=42; workers={workers}")
    with threadpool_limits(limits=workers):
        if training_state_path.exists():
            details = json.loads(training_state_path.read_text())
            if details["signature"] != signature or file_hash(model_path) != details["model_sha256"]:
                raise ValueError("Saved training checkpoint differs from current inputs/configuration")
            model = joblib.load(model_path)
            log("Loaded completed training checkpoint; detector fit is not repeated")
        else:
            tick = perf_counter()
            if name == "autoencoder":
                model, details = train_autoencoder(fit_x, validation_x[validation_y == 0],
                    model_dir / "epoch_checkpoint.joblib", signature, log)
                save_csv(pd.DataFrame(details.pop("history")), output / "training_history.csv")
                write_json(output / "architecture.json", {"layers": params["architecture"],
                    "hidden_activation": "relu", "output_activation": "linear", "framework": "scikit-learn MLPRegressor",
                    "objective": "input reconstruction", "reported_loss": "mean squared error"})
            else:
                model = build_model(name, params)
                if name == "xgboost":
                    model.fit(fit_x, fit_y, eval_set=[(validation_x, validation_y)], verbose=False)
                    details = {"best_iteration": int(model.best_iteration), "best_validation_logloss": float(model.best_score)}
                    history = model.evals_result()["validation_0"]["logloss"]
                    save_csv(pd.DataFrame({"round": np.arange(1, len(history) + 1), "validation_logloss": history}), output / "training_history.csv")
                    model.save_model(model_dir / "model.ubj")
                elif name == "isolation_forest":
                    model.fit(fit_x)
                    details = {}
                else:
                    model.fit(fit_x, fit_y)
                    details = {}
                details["training_time_seconds"] = perf_counter() - tick
            joblib.dump(model, model_path, compress=3)
            details.update(signature=signature, model_sha256=file_hash(model_path),
                           fitted_record_ids_sha256=ids_hash(fit_ids), num_training_records=len(fit_x),
                           benign_training_only=benign_training)
            write_json(training_state_path, details)
            log(f"Training checkpoint saved after {details['training_time_seconds']:.3f} seconds")
        selection_started = perf_counter()
        validation_scores = threat_scores(name, model, validation_x)
        if name in ("random_forest", "xgboost"):
            reference, reference_name = .5, "default"
        elif name == "isolation_forest":
            reference, reference_name = float(-model.offset_), "default"
        else:
            benign_training_scores = threat_scores(name, model, fit_x)
            reference, reference_name = float(np.quantile(benign_training_scores, .99)), "training_benign_99th_percentile_reference"
            np.savez_compressed(output / "benign_training_reconstruction_errors.npz",
                                record_id=fit_ids.astype(str), reconstruction_error=benign_training_scores)
        threshold, analysis = select_threshold(validation_y, validation_scores, reference, name in ("random_forest", "xgboost"))
        threshold_time = perf_counter() - selection_started
        save_csv(analysis, output / "threshold_analysis.csv")
        selected_validation = binary_metrics(validation_y, validation_scores, threshold)
        reference_validation = binary_metrics(validation_y, validation_scores, reference)
        write_json(output / "validation_metrics.json", {"optimized": selected_validation, "reference": reference_validation,
            "reference_name": reference_name, "selection_rule": THRESHOLD_RULE})
        frozen = {"selected_threshold": threshold, "reference_threshold": reference, "reference_name": reference_name,
                  "selection_rule": THRESHOLD_RULE, "validation_record_ids_sha256": data.split_hashes["validation"],
                  "frozen_before_test_scoring": True, "frozen_at_utc": datetime.now(timezone.utc).isoformat()}
        write_json(output / "frozen_threshold.json", frozen)
        log(f"FROZEN threshold={threshold:.9g}; validation F1={selected_validation['f1_score']:.4%}; no test metrics used")
        # The test view/labels are first requested only after the threshold is frozen.
        test_x, test_y, test_meta, test_prep_time = data.split("test", scaled)
        threat_scores(name, model, test_x[:min(1024, len(test_x))])
        inference_times = []
        for repeat in range(3):
            tick = perf_counter()
            current_scores = threat_scores(name, model, test_x)
            inference_times.append(perf_counter() - tick)
            if repeat == 0:
                test_scores = current_scores
            elif not np.allclose(test_scores, current_scores, rtol=0, atol=1e-12):
                raise ValueError("Scoring changed across timing repetitions")
    metrics = binary_metrics(test_y, test_scores, threshold)
    reference_metrics = binary_metrics(test_y, test_scores, reference)
    inference_time = float(np.median(inference_times))
    metrics.update(model=name, model_display_name=DISPLAY[name], status="completed",
                   training_time_seconds=details["training_time_seconds"], inference_time_seconds=inference_time,
                   inference_throughput_records_per_second=len(test_y) / inference_time,
                   inference_repetition_seconds=inference_times, threshold_selection_time_seconds=threshold_time,
                   num_training_records=len(fit_x), num_validation_records=len(validation_y), num_test_records=len(test_y),
                   available_training_records=len(train_y), input_feature_count=len(data.feature_names),
                   preprocessing_time_seconds={"train": train_prep_time, "validation": val_prep_time, "test": test_prep_time},
                   preprocessing_included_in_inference=False, timing_convention=TIMING, threshold_selection_rule=THRESHOLD_RULE,
                   test_record_ids_sha256=data.split_hashes["test"], validation_record_ids_sha256=data.split_hashes["validation"],
                   fitted_record_ids_sha256=ids_hash(fit_ids), reference_threshold=reference, reference_name=reference_name,
                   reference_metrics=reference_metrics, validation_f1_score=selected_validation["f1_score"],
                   score_definition="attack probability" if name in ("random_forest", "xgboost") else "negative Isolation Forest score_samples" if name == "isolation_forest" else "mean squared reconstruction error across 69 standardized features",
                   **{k: details[k] for k in ("best_epoch", "epochs_completed", "best_iteration") if k in details})
    write_json(output / "metrics.json", metrics)
    flat = {k: v for k, v in metrics.items() if isinstance(v, (int, float, bool)) or v is None}
    rows = [{"model": name, "configuration": "optimized", **flat},
            {"model": name, "configuration": reference_name, **flat, **reference_metrics}]
    save_csv(pd.DataFrame(rows), output / "metrics.csv")
    for split_name, labels, scores, meta in (("validation", validation_y, validation_scores, validation_meta), ("test", test_y, test_scores, test_meta)):
        predictions = pd.DataFrame({"record_id": meta.record_id, "actual_binary_label": labels,
            "original_attack_category": meta.original_label, "attack_category": meta.attack_category,
            "predicted_binary_label": (scores >= threshold).astype(np.int8), "model_score": scores})
        save_csv(predictions, output / f"{split_name}_predictions.csv")
    report = classification_report(test_y, test_scores >= threshold, labels=[0, 1], target_names=["BENIGN", "ATTACK"], zero_division=0, output_dict=True)
    (output / "classification_report.txt").write_text(classification_report(test_y, test_scores >= threshold, labels=[0, 1], target_names=["BENIGN", "ATTACK"], digits=6, zero_division=0), encoding="utf-8")
    report_rows = [{"class_or_average": k, **v} for k, v in report.items() if isinstance(v, dict)]
    save_csv(pd.DataFrame(report_rows), output / "classification_report.csv")
    fpr, tpr, thresholds = roc_curve(test_y, test_scores)
    save_csv(pd.DataFrame({"false_positive_rate": fpr, "true_positive_rate": tpr, "threshold": thresholds}), output / "roc_curve_data.csv")
    precision, recall, thresholds = precision_recall_curve(test_y, test_scores)
    save_csv(pd.DataFrame({"precision": precision, "recall": recall, "threshold": np.r_[thresholds, np.nan]}), output / "precision_recall_curve_data.csv")
    if name in ("isolation_forest", "autoencoder"):
        plotted_scores = np.log10(np.maximum(test_scores, 1e-12)) if name == "autoencoder" else test_scores
        edges = np.histogram_bin_edges(plotted_scores, bins=50)
        histogram = []
        for cls in (0, 1):
            counts, _ = np.histogram(plotted_scores[test_y == cls], bins=edges)
            histogram += [{"actual_binary_label": cls, "bin_lower": lo, "bin_upper": hi, "records": int(n), "fraction_within_class": n / counts.sum()} for lo, hi, n in zip(edges[:-1], edges[1:], counts)]
        save_csv(pd.DataFrame(histogram), output / "score_histogram.csv")
    if name == "autoencoder":
        positions = np.sort(np.random.default_rng(42).choice(len(test_y), size=min(2000, len(test_y)), replace=False))
        save_csv(pd.DataFrame({"test_position": positions, "record_id": test_meta.record_id.iloc[positions].to_numpy(),
                              "actual_binary_label": test_y[positions], "model_score": test_scores[positions]}), output / "reconstruction_error_plot_data.csv")
    provenance = {
        "model": name, "seed": 42, "cpu_workers": workers, "data_artifact_sha256": data.artifact_hashes,
        "split_record_ids_sha256": data.split_hashes, "fitted_record_ids_sha256": ids_hash(fit_ids),
        "experiment": experiment,
        "preprocessing": data.preprocessing_path,
        "preprocessing_fit_population": f"all {experiment} training rows only; detector fit population is specified separately",
        "detector_fit_population": params["training_population"], "input_features": data.feature_names,
        "source_commit_at_start": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
        "source_sha256": {str(p.relative_to(ROOT)).replace("\\", "/"): file_hash(p) for p in
            [ROOT / "scripts/train_individual.py", ROOT / "src/models/individual.py", ROOT / "src/models/autoencoder.py", ROOT / "src/evaluation/metrics.py"]},
        "python": platform.python_version(), "platform": platform.platform(),
        "packages": {p: importlib.metadata.version(p) for p in ("numpy", "pandas", "scikit-learn", "xgboost", "joblib", "matplotlib", "threadpoolctl")},
        "completed_at_utc": datetime.now(timezone.utc).isoformat(), "timing_convention": TIMING,
        "average_precision_definition": "sklearn average_precision_score on continuous scores; not trapezoidal PR-AUC",
    }
    write_json(output / "provenance.json", provenance)
    generate_model_figures(output)
    text = f"""# {DISPLAY[name]} individual experiment

Completed on the prepared {experiment} split; ATTACK is the positive class. This file reports overall individual metrics; category-specific held-out results are reported separately in Phase 4.

- Detector training records: {len(fit_x):,}; validation: {len(validation_y):,}; test: {len(test_y):,}; features: {len(data.feature_names)}.
- Fit population: {params['training_population']}.
- Optimized threshold: {threshold:.12g}, chosen exclusively by validation F1, then lower FPR and higher recall.
- Test accuracy: {metrics['accuracy']:.4%}; precision: {metrics['precision']:.4%}; recall: {metrics['recall']:.4%}; F1: {metrics['f1_score']:.4%}.
- ROC-AUC: {metrics['roc_auc']:.4%}; average precision: {metrics['average_precision']:.4%}. Average precision is not trapezoidal PR-AUC.
- Test FPR: {metrics['false_positive_rate']:.4%}; FNR: {metrics['false_negative_rate']:.4%}.
- Fit time: {metrics['training_time_seconds']:.3f} s; median scoring time: {inference_time:.6f} s; throughput: {metrics['inference_throughput_records_per_second']:,.1f} records/s.
- Reference threshold ({reference_name}): {reference:.12g}; reference test F1: {reference_metrics['f1_score']:.4%}.

{TIMING}

Preprocessing: `{data.preprocessing_path}`, fitted on this experiment's training rows only. IF/AE detector fitting uses benign rows only; validation labels are used to calibrate anomaly thresholds, so this is not a label-free end-to-end evaluation. The Autoencoder also uses independent benign validation for early stopping. No test labels influence training, early stopping or threshold selection.

Full predictions and fitted detectors are retained locally and ignored by Git. Their hashes are in completion.json. Compact curve tables, histograms, metrics, training history and provenance are tracked. Figures can be regenerated without models/prediction files using:

```powershell
.\\.venv\\Scripts\\python.exe -m scripts.train_individual --model {name} --experiment {experiment} --regenerate-figures
```

To execute/resume this experiment, omit `--regenerate-figures`. A completed run is verified and skipped; a saved training checkpoint avoids refitting. Related-flow/day correlation may remain despite exact duplicate separation. Rare-category supports are small, and standard-split results do not establish unseen-attack performance or final system selection.
"""
    (output / "experiment_summary.md").write_text(text, encoding="utf-8")
    log(f"COMPLETE {DISPLAY[name]} ({experiment}): precision={metrics['precision']:.4%}; recall={metrics['recall']:.4%}; F1={metrics['f1_score']:.4%}; FPR={metrics['false_positive_rate']:.4%}; threshold={threshold:.8g}; fit={details['training_time_seconds']:.3f}s; inference={inference_time:.6f}s; saved {result_root}/{name}/")
    artifacts = [model_path, *sorted(p for p in output.iterdir() if p.is_file() and p.name not in ("completion.json", "training_log.txt"))]
    write_json(completed, {"signature": signature, "model": name, "artifacts": [
        {"path": p.relative_to(ROOT).as_posix(), "bytes": p.stat().st_size, "sha256": file_hash(p)} for p in artifacts]})
    update_progress(experiment)
    return metrics


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", choices=(*MODELS, "all"), required=True)
    parser.add_argument("--workers", type=int, default=4, choices=range(1, 5))
    parser.add_argument("--regenerate-figures", action="store_true")
    parser.add_argument("--experiment", choices=("standard", "unseen_attack"), default="standard")
    args = parser.parse_args()
    names = MODELS if args.model == "all" else (args.model,)
    if args.regenerate_figures:
        for name in names:
            result_root = "results/individual" if args.experiment == "standard" else "results/unseen_attack/individual"
            generate_model_figures(ROOT / result_root / name)
        return
    data = StandardData(args.experiment)
    for name in names:
        run_model(name, data, args.workers)


if __name__ == "__main__":
    main()
