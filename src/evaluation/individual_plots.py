"""Regenerate individual-model figures from compact saved tables, without fitting."""

import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
import numpy as np
import pandas as pd

BLUE, RED, GOLD = "#35698b", "#a85252", "#aa8136"


def style():
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11,
                         "axes.spines.top": False, "axes.spines.right": False,
                         "figure.facecolor": "white", "axes.facecolor": "white",
                         "axes.titleweight": "bold", "savefig.dpi": 300})


def save(fig, path):
    fig.savefig(path, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def generate_model_figures(directory):
    style()
    metrics = json.loads((directory / "metrics.json").read_text())
    name = metrics["model_display_name"]
    threshold = metrics["selected_threshold"]
    fig, ax = plt.subplots(figsize=(5.8, 5), constrained_layout=True)
    matrix = np.array([[metrics["true_negatives"], metrics["false_positives"]],
                       [metrics["false_negatives"], metrics["true_positives"]]])
    im = ax.imshow(matrix, cmap="Blues", vmin=0)
    for (i, j), value in np.ndenumerate(matrix):
        ax.text(j, i, f"{value:,}", ha="center", va="center", fontsize=16,
                color="white" if value > matrix.max() * .5 else "black")
    ax.set(xticks=[0, 1], yticks=[0, 1], xticklabels=["BENIGN", "ATTACK"],
           yticklabels=["BENIGN", "ATTACK"], xlabel="Predicted label", ylabel="Actual label",
           title=f"{name}: test confusion matrix")
    fig.colorbar(im, ax=ax, label="Records", shrink=.8)
    save(fig, directory / "confusion_matrix.png")
    roc = pd.read_csv(directory / "roc_curve_data.csv")
    fig, ax = plt.subplots(figsize=(6.5, 5), constrained_layout=True)
    ax.plot(roc.false_positive_rate, roc.true_positive_rate, color=BLUE,
            label=f"ROC-AUC {metrics['roc_auc']:.2%}")
    ax.plot([0, 1], [0, 1], color="gray", linestyle="--", linewidth=1)
    ax.set(xlim=(0, 1), ylim=(0, 1.02), xlabel="False positive rate", ylabel="Attack recall",
           title=f"{name}: test ROC curve")
    ax.xaxis.set_major_formatter(PercentFormatter(1)); ax.yaxis.set_major_formatter(PercentFormatter(1))
    ax.legend(loc="lower right")
    save(fig, directory / "roc_curve.png")
    pr = pd.read_csv(directory / "precision_recall_curve_data.csv")
    fig, ax = plt.subplots(figsize=(6.5, 5), constrained_layout=True)
    ax.step(pr.recall, pr.precision, where="post", color=BLUE,
            label=f"Average precision {metrics['average_precision']:.2%}")
    prevalence = (metrics["true_positives"] + metrics["false_negatives"]) / metrics["num_test_records"]
    ax.axhline(prevalence, color="gray", linestyle="--", label=f"Attack prevalence {prevalence:.2%}")
    ax.set(xlim=(0, 1), ylim=(0, 1.02), xlabel="Attack recall", ylabel="Attack precision",
           title=f"{name}: test precision-recall curve")
    ax.xaxis.set_major_formatter(PercentFormatter(1)); ax.yaxis.set_major_formatter(PercentFormatter(1))
    ax.legend(loc="lower left", fontsize=9)
    save(fig, directory / "precision_recall_curve.png")
    keys = ["accuracy", "precision", "recall", "f1_score", "specificity", "balanced_accuracy", "roc_auc", "average_precision"]
    labels = ["Accuracy", "Precision", "Recall", "F1", "Specificity", "Balanced\naccuracy", "ROC-AUC", "Average\nprecision"]
    fig, ax = plt.subplots(figsize=(10.5, 5), constrained_layout=True)
    bars = ax.bar(labels, [metrics[k] for k in keys], color=BLUE)
    ax.bar_label(bars, labels=[f"{metrics[k]:.1%}" for k in keys], padding=4, fontsize=9)
    ax.set(ylim=(0, 1.16), ylabel="Metric value", title=f"{name}: optimized-threshold test metrics")
    ax.yaxis.set_major_formatter(PercentFormatter(1))
    save(fig, directory / "performance_metrics.png")
    analysis = pd.read_csv(directory / "threshold_analysis.csv")
    fig, ax = plt.subplots(figsize=(8, 5), constrained_layout=True)
    for key, color, label in [("f1_score", BLUE, "Validation F1"), ("recall", RED, "Validation recall"), ("false_positive_rate", GOLD, "Validation FPR")]:
        ax.plot(analysis.threshold, analysis[key], color=color, label=label)
    ax.axvline(threshold, color="black", linestyle="--", label=f"Selected {threshold:.6g}")
    if metrics["model"] == "autoencoder":
        ax.set_xscale("symlog", linthresh=max(abs(threshold) / 100, 1e-10))
    ax.set(ylim=(0, 1.04), xlabel="Threat-score threshold" + (" (symlog scale)" if metrics["model"] == "autoencoder" else ""),
           ylabel="Metric value", title=f"{name}: validation-only threshold search")
    ax.yaxis.set_major_formatter(PercentFormatter(1))
    ax.legend(loc="best", fontsize=9)
    save(fig, directory / "threshold_analysis.png")
    if metrics["model"] in ("isolation_forest", "autoencoder"):
        histogram = pd.read_csv(directory / "score_histogram.csv")
        fig, ax = plt.subplots(figsize=(8.5, 5), constrained_layout=True)
        for cls, color, label in [(0, BLUE, "BENIGN"), (1, RED, "ATTACK")]:
            part = histogram[histogram.actual_binary_label == cls]
            edges = np.r_[part.bin_lower.to_numpy(), part.bin_upper.iloc[-1]]
            ax.stairs(part.fraction_within_class, edges, color=color, label=label, linewidth=1.7)
        log_scale = metrics["model"] == "autoencoder"
        plotted_threshold = np.log10(max(threshold, 1e-12)) if log_scale else threshold
        ax.axvline(plotted_threshold, color="black", linestyle="--", label=f"Threshold {threshold:.6g}")
        ax.set(xlabel="log10(reconstruction MSE; floor 1e-12)" if log_scale else "Threat score = negative score_samples",
               ylabel="Fraction within each class", title=f"{name}: test score distributions")
        ax.yaxis.set_major_formatter(PercentFormatter(1))
        ax.legend(loc="best", fontsize=9)
        save(fig, directory / ("reconstruction_error_distribution.png" if log_scale else "anomaly_score_distribution.png"))
    if metrics["model"] == "autoencoder":
        history = pd.read_csv(directory / "training_history.csv")
        fig, ax = plt.subplots(figsize=(8, 5), constrained_layout=True)
        ax.plot(history.epoch, history.training_mse, color=BLUE, marker="o", markersize=3, label="Benign training MSE")
        ax.plot(history.epoch, history.benign_validation_mse, color=RED, marker="o", markersize=3, label="Independent benign validation MSE")
        ax.axvline(metrics["best_epoch"], color="gray", linestyle="--", label=f"Restored epoch {metrics['best_epoch']}")
        ax.set(xlabel="Epoch", ylabel="Mean squared reconstruction error", title="Autoencoder: training and validation loss")
        ax.legend(fontsize=9)
        save(fig, directory / "training_validation_loss.png")
        plotted = pd.read_csv(directory / "reconstruction_error_plot_data.csv")
        fig, ax = plt.subplots(figsize=(10, 5), constrained_layout=True)
        for cls, color, label in [(0, BLUE, "BENIGN"), (1, RED, "ATTACK")]:
            subset = plotted[plotted.actual_binary_label == cls]
            ax.scatter(subset.test_position, np.maximum(subset.model_score, 1e-12), s=9, alpha=.55, color=color, label=label)
        ax.axhline(max(threshold, 1e-12), color="black", linestyle="--", label=f"Threshold {threshold:.6g}")
        ax.set_yscale("log")
        ax.set(xlabel="Position in fixed test split (seeded display subset)", ylabel="Reconstruction MSE (log scale; floor 1e-12)",
               title="Autoencoder: frozen threshold on held-out test records")
        ax.legend(loc="best", fontsize=9)
        save(fig, directory / "reconstruction_error_threshold.png")
