"""Deterministic CICIDS2017 cleaning, grouping and train-only preprocessing."""

from __future__ import annotations

import hashlib
import re
from collections import Counter

import numpy as np
import pandas as pd
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler

SEED = 42
FILES = (
    "Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv",
    "Friday-WorkingHours-Afternoon-PortScan.pcap_ISCX.csv",
    "Friday-WorkingHours-Morning.pcap_ISCX.csv",
    "Monday-WorkingHours.pcap_ISCX.csv",
    "Thursday-WorkingHours-Afternoon-Infilteration.pcap_ISCX.csv",
    "Thursday-WorkingHours-Morning-WebAttacks.pcap_ISCX.csv",
    "Tuesday-WorkingHours.pcap_ISCX.csv",
    "Wednesday-workingHours.pcap_ISCX.csv",
)
CATEGORIES = {
    "BENIGN": "BENIGN", "PortScan": "PortScan", "DDoS": "DDoS",
    "DoS Hulk": "DoS", "DoS GoldenEye": "DoS", "DoS slowloris": "DoS",
    "DoS Slowhttptest": "DoS", "FTP-Patator": "Brute force",
    "SSH-Patator": "Brute force", "Bot": "Bot", "Infiltration": "Infiltration",
    "Web Attack - Brute Force": "Web attacks", "Web Attack - XSS": "Web attacks",
    "Web Attack - Sql Injection": "Web attacks", "Heartbleed": "Heartbleed",
}
IDENTIFIERS = {"flow id", "source ip", "destination ip", "src ip", "dst ip", "timestamp", "simillarhttp"}


def normalize_column(value):
    return re.sub(r"\s+", " ", str(value).replace("\ufeff", "").strip())


def normalize_category(value):
    text = normalize_column(value)
    text = text.replace("\u2013", "-").replace("\u2014", "-").replace("\x96", "-")
    # Some distributed CSV copies already contain a literal Unicode replacement
    # character in the Web Attack separator. Repair only the three known labels;
    # retain original_label verbatim and reject other unexpected categories.
    text = re.sub(r"^Web Attack \ufffd (Brute Force|XSS|Sql Injection)$", r"Web Attack - \1", text)
    return re.sub(r"\s+", " ", text)


def numeric_frame(frame, names):
    """Return finite numeric data and disjoint missing/invalid/infinity counters.

    Values are not downcast: float64 preserves the precision used for duplicate
    grouping. NaN, missing and infinite values will be imputed after splitting.
    """
    raw = frame[names]
    missing = raw.isna()
    numeric = raw.apply(pd.to_numeric, errors="coerce").astype("float64")
    invalid = numeric.isna() & ~missing
    # Inspect whitespace only where conversion failed, avoiding string operations
    # on hundreds of millions of already-valid numeric cells.
    for name in names:
        bad = invalid[name]
        if bad.any():
            blank = raw.loc[bad, name].str.strip().eq("")
            indices = blank.index[blank]
            missing.loc[indices, name] = True
            invalid.loc[indices, name] = False
    values = numeric.to_numpy(copy=True)
    infinite = np.isinf(values)
    counts = pd.DataFrame({
        "feature": names, "missing": missing.sum().to_numpy(),
        "invalid_nonnumeric": invalid.sum().to_numpy(),
        "positive_infinity": np.isposinf(values).sum(axis=0),
        "negative_infinity": np.isneginf(values).sum(axis=0),
    })
    modified_rows = (missing.to_numpy() | invalid.to_numpy() | infinite).any(axis=1)
    values[infinite] = np.nan
    return values, counts, modified_rows


def fingerprints(values):
    """SHA-256 of ordered little-endian float64 values, with canonical NaN/zero.

    Equality is numerical after cleaning, not textual CSV byte equality. Labels
    and provenance never participate in a feature fingerprint.
    """
    array = np.array(values, dtype="<f8", order="C", copy=True)
    array[array == 0] = 0.0
    array[np.isnan(array)] = np.nan
    return [hashlib.sha256(row.tobytes()).digest() for row in array]


def sample_quotas(counts, target=200_000, floor=1_000):
    """Proportional allocation with a minority-category floor and exact total."""
    counts = {k: int(v) for k, v in sorted(counts.items()) if v > 0}
    target = min(target, sum(counts.values()))
    quotas = {k: min(n, floor) for k, n in counts.items()}
    if sum(quotas.values()) > target:
        raise ValueError("Sample size is too small for the category floor; increase size or reduce --category-floor.")
    remaining = target - sum(quotas.values())
    capacity = {k: counts[k] - quotas[k] for k in counts}
    total_capacity = sum(capacity.values())
    if total_capacity:
        exact = {k: remaining * capacity[k] / total_capacity for k in counts}
        additions = {k: int(v) for k, v in exact.items()}
        for k in sorted(counts, key=lambda k: (-(exact[k] - additions[k]), k))[:remaining - sum(additions.values())]:
            additions[k] += 1
        quotas = {k: quotas[k] + additions[k] for k in counts}
    assert sum(quotas.values()) == target
    return quotas


def stratified_indices(categories, eligible=None, seed=SEED):
    """Split unique feature groups by category; approximate 60/20/20."""
    eligible = np.arange(len(categories)) if eligible is None else np.asarray(eligible)
    rng = np.random.default_rng(seed)
    result = {name: [] for name in ("train", "validation", "test")}
    for category in sorted(set(categories[eligible])):
        indices = eligible[categories[eligible] == category].copy()
        rng.shuffle(indices)
        n = len(indices)
        if n >= 3:
            train_n = max(1, min(n - 2, int(round(n * .6))))
            val_n = max(1, min(n - train_n - 1, int(round(n * .2))))
        else:
            train_n, val_n = n, 0
        for name, part in zip(result, (indices[:train_n], indices[train_n:train_n + val_n], indices[train_n + val_n:])):
            result[name].extend(part.tolist())
    return {k: np.sort(v).astype(np.int32) for k, v in result.items()}


def fit_preprocessor(values, features, train_indices, record_ids, experiment):
    """The only learned-preprocessing entry point; receives training rows only."""
    train = values[train_indices]
    finite = np.isfinite(train)
    nonempty = finite.any(axis=0)
    low = np.min(np.where(finite, train, np.inf), axis=0)
    high = np.max(np.where(finite, train, -np.inf), axis=0)
    keep = nonempty & (low != high)
    if not keep.any():
        raise ValueError("No usable nonconstant training features remain")
    imputer = SimpleImputer(strategy="median", keep_empty_features=True)
    imputed = imputer.fit_transform(train[:, keep])
    scaler = StandardScaler().fit(imputed)
    return {
        "experiment": experiment, "input_features": list(features),
        "output_features": list(np.asarray(features)[keep]), "keep_mask": keep,
        "removed_features": {name: ("all_missing_in_training" if not nonempty[i] else "constant_in_training") for i, name in enumerate(features) if not keep[i]},
        "imputer": imputer, "scaler": scaler,
        "fitted_on": "training rows only", "training_rows": len(train_indices),
        "training_record_ids_sha256": hashlib.sha256("\n".join(record_ids[train_indices]).encode()).hexdigest(),
        "tree_and_isolation_forest_view": "median-imputed, unscaled float64",
        "autoencoder_view": "median-imputed, training-mean/standard-deviation scaled float64",
    }


def transform(values, bundle, scaled=False):
    output = bundle["imputer"].transform(values[:, bundle["keep_mask"]])
    return bundle["scaler"].transform(output) if scaled else output


def prune_equivalent(indices, hashes, categories, forbidden=()):
    """Keep one representative; drop conflicting categories and prior-split overlap."""
    forbidden = set(forbidden)
    groups = {}
    for i in indices:
        groups.setdefault(hashes[int(i)], []).append(int(i))
    kept = []
    reasons = Counter()
    for fingerprint, rows in groups.items():
        if fingerprint in forbidden:
            reasons["overlap_with_earlier_split"] += len(rows)
        elif len(set(categories[rows])) > 1:
            reasons["conflicting_category_after_imputation"] += len(rows)
        else:
            kept.append(rows[0])
            reasons["duplicate_after_imputation"] += len(rows) - 1
    return np.sort(kept).astype(np.int32), dict(reasons)


def prepare_experiment(values, metadata, features, name, heldout=None):
    categories = metadata["attack_category"].to_numpy()
    record_ids = metadata["record_id"].to_numpy()
    known = np.flatnonzero(categories != heldout) if heldout else np.arange(len(metadata))
    splits = stratified_indices(categories, known)
    if heldout:
        splits["test"] = np.sort(np.concatenate([splits["test"], np.flatnonzero(categories == heldout)])).astype(np.int32)
    initial_sizes = {k: len(v) for k, v in splits.items()}
    pruning = []
    # If imputation/constant-feature removal collapses training rows, clean and
    # refit on that smaller training set. Evaluation rows never affect this loop.
    for iteration in range(10):
        bundle = fit_preprocessor(values, features, splits["train"], record_ids, name)
        hashes = fingerprints(transform(values, bundle))
        keep, reasons = prune_equivalent(splits["train"], hashes, categories)
        if len(keep) == len(splits["train"]):
            break
        pruning.append({"split": "train", "iteration": iteration, **reasons})
        splits["train"] = keep
    else:
        raise RuntimeError("Training-only duplicate cleanup did not converge")
    seen = {hashes[int(i)] for i in splits["train"]}
    for split in ("validation", "test"):
        keep, reasons = prune_equivalent(splits[split], hashes, categories, seen)
        pruning.append({"split": split, **reasons})
        splits[split] = keep
        seen.update(hashes[int(i)] for i in keep)
    if any(len(indices) == 0 for indices in splits.values()):
        raise ValueError("Insufficient data for nonempty train/validation/test splits")
    verify_experiment(values, metadata, bundle, splits, heldout)
    return bundle, splits, {"initial_sizes": initial_sizes, "final_sizes": {k: len(v) for k, v in splits.items()}, "post_transform_pruning": pruning}


def verify_experiment(values, metadata, bundle, splits, heldout=None):
    labels = metadata["binary_label"].to_numpy()
    categories = metadata["attack_category"].to_numpy()
    assert np.array_equal(labels, (categories != "BENIGN").astype(np.int8))
    assert not any(n.lower() in IDENTIFIERS | {"label", "target", "binary_label", "attack_category", "source_file", "original_label"} for n in bundle["output_features"])
    assert bundle["output_features"] == list(np.asarray(bundle["input_features"])[bundle["keep_mask"]])
    assert len(splits["train"]) == bundle["training_rows"]
    ids = metadata["record_id"].to_numpy()
    assert hashlib.sha256("\n".join(ids[splits["train"]]).encode()).hexdigest() == bundle["training_record_ids_sha256"]
    # Independently recompute learned statistics from the final training indices.
    train = values[splits["train"]][:, bundle["keep_mask"]]
    assert np.allclose(np.nanmedian(train, axis=0), bundle["imputer"].statistics_)
    train_imputed = bundle["imputer"].transform(train)
    assert np.allclose(train_imputed.mean(axis=0), bundle["scaler"].mean_)
    assert np.allclose(train_imputed.var(axis=0), bundle["scaler"].var_)
    id_sets, raw_sets, imputed_sets, scaled_sets = [], [], [], []
    for split, indices in splits.items():
        assert set(labels[indices]) == {0, 1}, f"{split} lacks a binary class"
        if heldout and split != "test":
            assert not np.any(categories[indices] == heldout)
        imputed = transform(values[indices], bundle)
        scaled = bundle["scaler"].transform(imputed)
        assert np.isfinite(imputed).all() and np.isfinite(scaled).all()
        id_sets.append(set(indices.tolist()))
        raw_sets.append(set(fingerprints(values[indices])))
        imputed_sets.append(set(fingerprints(imputed)))
        scaled_sets.append(set(fingerprints(scaled)))
    for sets in (id_sets, raw_sets, imputed_sets, scaled_sets):
        for i in range(3):
            for j in range(i + 1, 3):
                assert not sets[i] & sets[j], "Cross-split duplicate feature records"
    if heldout:
        test_categories = categories[splits["test"]]
        assert np.any(test_categories == heldout)
        assert np.any((test_categories != heldout) & (test_categories != "BENIGN"))
    return True
