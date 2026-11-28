"""Compare the four completed individual experiments; no final system selection."""

import json
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
import numpy as np
import pandas as pd

from src.paths import ROOT
from src.evaluation.individual_plots import save, style
from src.models.individual import DISPLAY

ORDER = ("random_forest", "xgboost", "isolation_forest", "autoencoder")
COLORS = ("#35698b", "#48857c", "#a85252", "#aa8136")


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    output = ROOT / "results/comparison"
    output.mkdir(parents=True, exist_ok=True)
    results = []
    for name in ORDER:
        directory = ROOT / "results/individual" / name
        if not (directory / "completion.json").exists():
            raise RuntimeError(f"Cannot produce a four-model comparison: {name} is not complete")
        results.append(json.loads((directory / "metrics.json").read_text()))
    if len({m["test_record_ids_sha256"] for m in results}) != 1 or len({m["num_test_records"] for m in results}) != 1:
        raise ValueError("Models were not evaluated on identical test records")
    keys = ["model", "model_display_name", "accuracy", "precision", "recall", "f1_score", "specificity",
            "balanced_accuracy", "roc_auc", "average_precision", "false_positive_rate", "false_negative_rate",
            "true_positives", "true_negatives", "false_positives", "false_negatives", "selected_threshold",
            "training_time_seconds", "inference_time_seconds", "inference_throughput_records_per_second",
            "num_training_records", "num_validation_records", "num_test_records"]
    table = pd.DataFrame([{k: m[k] for k in keys} for m in results])
    table.to_csv(output / "individual_model_comparison.csv", index=False, float_format="%.17g", lineterminator="\n")
    ranked = lambda names: sorted([m for m in results if m["model"] in names], key=lambda m: (-m["f1_score"], m["false_positive_rate"], -m["recall"]))[0]["model"]
    comparison = {
        "models": table.to_dict("records"), "test_record_ids_sha256": results[0]["test_record_ids_sha256"],
        "timing_convention": results[0]["timing_convention"],
        "strongest_supervised_by_observed_test_f1": ranked(("random_forest", "xgboost")),
        "strongest_unsupervised_by_observed_test_f1": ranked(("isolation_forest", "autoencoder")),
        "comparison_rule": "Descriptive test-F1 ranking within supervised/unsupervised groups; ties use lower FPR then higher recall. Not a final overall project-model selection.",
        "final_project_model_selected": False,
        "limitations": ["Residual capture/day correlation despite exact-duplicate separation",
                        "Small rare-category test supports", "Thresholds are validation-calibrated, including anomaly detectors",
                        "Single seed and fixed split; timing depends on this machine and workload",
                        "Standard-split results do not measure held-out-category performance"],
    }
    (output / "individual_model_comparison.json").write_text(json.dumps(comparison, indent=2) + "\n", encoding="utf-8")
    style()
    labels = [DISPLAY[name] for name in ORDER]
    fig, ax = plt.subplots(figsize=(11, 5.5), constrained_layout=True)
    x = np.arange(4)
    for offset, key, color, label in zip((-1.5, -.5, .5, 1.5), ("accuracy", "precision", "recall", "f1_score"), COLORS, ("Accuracy", "Precision", "Recall", "F1")):
        bars = ax.bar(x + offset * .19, table[key], width=.18, color=color, label=label)
        ax.bar_label(bars, labels=[f"{value:.1%}" for value in table[key]], padding=3, fontsize=8)
    ax.set_xticks(x, labels)
    ax.set(ylim=(0, 1.25), ylabel="Test metric", title="Individual detectors: validation-optimized test results")
    ax.yaxis.set_major_formatter(PercentFormatter(1))
    ax.legend(loc="upper center", ncol=4, frameon=False)
    save(fig, output / "individual_model_performance.png")
    for kind in ("roc", "precision_recall"):
        fig, ax = plt.subplots(figsize=(7.5, 6), constrained_layout=True)
        for result, color in zip(results, COLORS):
            data = pd.read_csv(ROOT / "results/individual" / result["model"] / f"{kind}_curve_data.csv")
            if kind == "roc":
                ax.plot(data.false_positive_rate, data.true_positive_rate, color=color,
                        label=f"{result['model_display_name']}: AUC {result['roc_auc']:.2%}")
            else:
                ax.step(data.recall, data.precision, where="post", color=color,
                        label=f"{result['model_display_name']}: AP {result['average_precision']:.2%}")
        if kind == "roc":
            ax.plot([0, 1], [0, 1], linestyle="--", color="gray", linewidth=1)
        else:
            prevalence = (results[0]["true_positives"] + results[0]["false_negatives"]) / results[0]["num_test_records"]
            ax.axhline(prevalence, linestyle="--", color="gray", linewidth=1, label=f"Attack prevalence {prevalence:.2%}")
        ax.set(xlim=(0, 1), ylim=(0, 1.02), xlabel="False positive rate" if kind == "roc" else "Attack recall",
               ylabel="Attack recall" if kind == "roc" else "Attack precision",
               title="Combined test ROC curves" if kind == "roc" else "Combined test precision-recall curves (AP, not trapezoidal area)")
        ax.xaxis.set_major_formatter(PercentFormatter(1)); ax.yaxis.set_major_formatter(PercentFormatter(1))
        ax.legend(loc="lower right" if kind == "roc" else "lower left", fontsize=9)
        save(fig, output / f"combined_{kind}_curves.png")
    fig, ax = plt.subplots(figsize=(8, 5), constrained_layout=True)
    bars = ax.bar(labels, table.false_positive_rate, color=COLORS, width=.6)
    ax.bar_label(bars, labels=[f"{v:.3%}\n({int(n):,} FP)" for v, n in zip(table.false_positive_rate, table.false_positives)], padding=5, fontsize=10)
    ax.set(ylim=(0, max(table.false_positive_rate.max() * 1.3, .01)), ylabel="False positive rate", title="False alerts on the same benign test records")
    ax.yaxis.set_major_formatter(PercentFormatter(1))
    save(fig, output / "false_positive_rate_comparison.png")
    fig, axes = plt.subplots(1, 2, figsize=(12, 5), constrained_layout=True)
    for ax, key, title in zip(axes, ("training_time_seconds", "inference_time_seconds"), ("Training phase (monitoring/checkpoints included)", "Full-test scoring: median of three passes")):
        bars = ax.bar(labels, table[key], color=COLORS, width=.6)
        ax.bar_label(bars, labels=[f"{v:.3f}s" for v in table[key]], padding=4, fontsize=9)
        ax.set(ylim=(0, table[key].max() * 1.22), ylabel="Seconds", title=title)
        ax.tick_params(axis="x", rotation=20)
    save(fig, output / "training_inference_time_comparison.png")
    summary = ["# Individual model comparison", "",
               "All models use the same standard test records, with ATTACK as the positive class. Thresholds were frozen using validation only.", "",
               "| Model | Precision | Recall | F1 | ROC-AUC | Average precision | FPR | Fit s | Inference s |",
               "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for m in results:
        summary.append(f"| {m['model_display_name']} | {m['precision']:.2%} | {m['recall']:.2%} | {m['f1_score']:.2%} | {m['roc_auc']:.2%} | {m['average_precision']:.2%} | {m['false_positive_rate']:.3%} | {m['training_time_seconds']:.3f} | {m['inference_time_seconds']:.6f} |")
    summary += ["", f"Strongest supervised detector by observed test F1: **{DISPLAY[comparison['strongest_supervised_by_observed_test_f1']]}**.",
                f"Strongest unsupervised detector by observed test F1: **{DISPLAY[comparison['strongest_unsupervised_by_observed_test_f1']]}**.",
                "These are descriptive within-group comparisons, not a final overall project-model selection.", "",
                results[0]["timing_convention"], "",
                "AP is average precision calculated from continuous scores; it is not trapezoidal PR-AUC. IF/AE detectors fit benign training rows only, with validation-label-calibrated thresholds. Their Phase 2 scaler/imputer was fitted on the full standard training partition and is reused unchanged.", "",
                "Limitations: " + "; ".join(comparison["limitations"]) + ".", "",
                "Regenerate comparison tables/figures with `python -m scripts.compare_individual`; no retraining or large local model artifacts are required.", ""]
    (output / "individual_model_comparison.md").write_text("\n".join(summary), encoding="utf-8")
    print(table[["model_display_name", "precision", "recall", "f1_score", "false_positive_rate", "training_time_seconds", "inference_time_seconds"]].to_string(index=False))
    print(f"Strongest supervised: {DISPLAY[comparison['strongest_supervised_by_observed_test_f1']]}; strongest unsupervised: {DISPLAY[comparison['strongest_unsupervised_by_observed_test_f1']]}. No final system model selected.")


if __name__ == "__main__":
    main()
