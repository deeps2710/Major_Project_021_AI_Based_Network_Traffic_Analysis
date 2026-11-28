"""Shared positive-class metrics and validation-only threshold selection."""

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, confusion_matrix, roc_auc_score


def binary_metrics(labels, scores, threshold):
    labels = np.asarray(labels, dtype=np.int8)
    scores = np.asarray(scores, dtype=np.float64)
    if len(labels) != len(scores) or not np.isfinite(scores).all():
        raise ValueError("Scores must be finite and align with labels")
    if not set(labels).issubset({0, 1}):
        raise ValueError("Expected binary labels with ATTACK=1")
    predictions = (scores >= threshold).astype(np.int8)
    tn, fp, fn, tp = confusion_matrix(labels, predictions, labels=[0, 1]).ravel()
    ratio = lambda a, b: float(a / b) if b else 0.0
    recall, specificity = ratio(tp, tp + fn), ratio(tn, tn + fp)
    return {
        "accuracy": ratio(tp + tn, len(labels)), "precision": ratio(tp, tp + fp),
        "recall": recall, "f1_score": ratio(2 * tp, 2 * tp + fp + fn),
        "specificity": specificity, "balanced_accuracy": (recall + specificity) / 2,
        "roc_auc": float(roc_auc_score(labels, scores)) if len(set(labels)) == 2 else None,
        "average_precision": float(average_precision_score(labels, scores)),
        "false_positive_rate": ratio(fp, fp + tn), "false_negative_rate": ratio(fn, fn + tp),
        "true_positives": int(tp), "true_negatives": int(tn),
        "false_positives": int(fp), "false_negatives": int(fn),
        "selected_threshold": float(threshold), "records": len(labels),
    }


def select_threshold(validation_labels, validation_scores, reference_threshold=None, supervised=False):
    """At most 73 candidates: validation quantiles, optional probability grid and reference.

    Rank by F1 descending, false-positive rate ascending, attack recall descending,
    then threshold ascending. Test data is deliberately absent from this interface.
    """
    scores = np.asarray(validation_scores, dtype=np.float64)
    if not len(scores) or not np.isfinite(scores).all():
        raise ValueError("Finite nonempty validation scores required")
    candidates = list(np.quantile(scores, np.linspace(0, 1, 51)))
    candidates += [np.nextafter(scores.min(), -np.inf), np.nextafter(scores.max(), np.inf)]
    if reference_threshold is not None:
        candidates.append(float(reference_threshold))
    if supervised:
        candidates += list(np.linspace(.05, .95, 19))
    rows = [binary_metrics(validation_labels, scores, float(t)) for t in sorted(set(candidates))]
    table = pd.DataFrame(rows).rename(columns={"selected_threshold": "threshold"})
    rank = table.sort_values(["f1_score", "false_positive_rate", "recall", "threshold"],
                             ascending=[False, True, False, True], kind="stable")
    chosen = float(rank.iloc[0].threshold)
    table["selected"] = table.threshold.eq(chosen)
    table["is_reference"] = table.threshold.eq(reference_threshold) if reference_threshold is not None else False
    return chosen, table
