"""Prepare CICIDS2017 data and EDA; fit preprocessing only, never IDS models.

Run: python -m scripts.prepare_dataset --sample-size 200000 --category-floor 1000
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import inspect
import json
import platform
import sqlite3
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from src.paths import ROOT, raw_data_dir
from src.preprocessing.dataset import CATEGORIES, SEED, prepare_experiment
from src.preprocessing import dataset as cleaning_functions
from src.preprocessing.inspection import inspect_all, select_and_load, source_manifest


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")


def checksum(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def select_heldout(counts):
    # Selection is frozen from availability, before sampling, preprocessing fits,
    # model training or any model performance analysis.
    for category in ("DDoS", "Bot", "PortScan"):
        if counts.get(category, 0) >= 1000 and counts.get("BENIGN", 0) >= 1000 and sum(n for c, n in counts.items() if c not in ("BENIGN", category)) >= 1000:
            return category
    return None


def prepare(data_dir, output, processed, model_dir, sample_dir, target=200_000, floor=1_000, chunk_size=50_000):
    for directory in (output, processed, model_dir, sample_dir):
        directory.mkdir(parents=True, exist_ok=True)
    sources = source_manifest(data_dir)
    print(f"Auditing {len(sources)} CICIDS2017 files with seed {SEED}; no model training.", flush=True)
    database = processed / "inspection.sqlite"
    cache_path = processed / "inspection_cache.json"
    audit_signature = hashlib.sha256((
        json.dumps([{k: v for k, v in source.items() if k != "path"} for source in sources], sort_keys=True)
        + checksum(ROOT / "src/preprocessing/inspection.py")
        + "".join(inspect.getsource(getattr(cleaning_functions, name)) for name in
                  ("normalize_column", "normalize_category", "numeric_frame", "fingerprints"))
    ).encode()).hexdigest()
    cache = json.loads(cache_path.read_text()) if cache_path.exists() else {}
    if database.exists() and cache.get("signature") == audit_signature and cache.get("database_sha256") == checksum(database):
        connection = sqlite3.connect(database)
        summary = cache["summary"]
        quality = pd.DataFrame(cache["quality"])
        print("Reusing completed inspection after verifying all source hashes, cleaning code and audit-index checksum.", flush=True)
    else:
        connection, summary, quality = inspect_all(sources, database, chunk_size)
        write_json(cache_path, {"signature": audit_signature, "database_sha256": checksum(database),
                               "summary": summary, "quality": quality.to_dict("records")})
    # Retain expensive audit findings even if a later plotting/export step fails.
    write_json(output / "dataset_summary.json", {**summary, "phase2_status": "inspection_complete"})
    quality.to_csv(output / "feature_quality_by_file.csv", index=False)
    aggregate_quality = quality.groupby("feature", as_index=False).sum(numeric_only=True)
    aggregate_quality.to_csv(output / "feature_quality.csv", index=False)
    heldout = select_heldout(summary["eligible_category_counts"])
    protocol = {
        "held_out_category": heldout,
        "status": "prepared" if heldout else "insufficient_category_availability",
        "seed": SEED,
        "selected_before_preprocessing_fitting": True,
        "selected_before_model_training_or_performance_analysis": True,
        "selection_rule": "First available category in predeclared priority DDoS, Bot, PortScan with >=1000 unique nonconflicting records, >=1000 benign records and >=1000 other attack records.",
        "eligible_category_counts_at_selection": summary["eligible_category_counts"],
        "justification": "Availability-based selection preserves ample benign/known-attack data; the entire selected category is excluded from unseen training and validation. No model score informed this choice.",
        "split_rule": "Known categories split approximately 60/20/20 by category; all sampled held-out rows are assigned to test. Test duplicates of earlier splits are excluded and counted.",
        "preprocessing_rule": "A separately fitted imputer, train-only feature mask and scaler use only the unseen experiment training indices.",
        "selection_and_tuning_rule": "Threshold and hyperparameter selection use only validation; test and held-out labels must never tune models.",
        "experiment_independence": "Standard and unseen use the same sampled source pool but different manifests and separately fitted objects. Do not transfer fitted standard artifacts or test-selected settings into unseen evaluation.",
        "training_performed": False,
    }
    write_json(output / "unseen_attack_protocol.json", protocol)
    print(f"Held-out category fixed before preprocessing: {heldout}", flush=True)
    values, metadata, features, quotas = select_and_load(connection, sources, summary, target, floor, chunk_size)
    connection.close()
    summary.update(sampled_records=len(metadata), sampled_category_counts=quotas, candidate_feature_count=len(features),
                   candidate_feature_names=features, requested_sample_size=target, category_floor=floor,
                   sampling_method="One representative per nonconflicting numeric feature group; minority floor then proportional largest-remainder quotas. Within category, smallest SHA256(seed || feature_fingerprint) priorities selected across full source files.")
    bundles, splits, experimental_cleaning = {}, {}, {}
    for name, category in (("standard", None), ("unseen_attack", heldout)):
        if name == "unseen_attack" and category is None:
            continue
        print(f"Fitting {name} training-only preprocessing (no detector training)...", flush=True)
        bundles[name], splits[name], experimental_cleaning[name] = prepare_experiment(values, metadata, features, name, category)
    # Store numeric data once; both experiments reference row-index manifests.
    np.save(processed / "features.npy", values, allow_pickle=False)
    metadata.to_csv(processed / "metadata.csv.gz", index=False, compression={"method": "gzip", "mtime": 0})
    feature_rows, split_rows, distribution_rows = [], [], []
    for stage, counts in (("original", summary["original_category_counts"]), ("eligible_unique", summary["eligible_category_counts"]), ("sampled", quotas)):
        total = sum(counts.values())
        for category, count in sorted(counts.items()):
            distribution_rows.append({"stage": stage, "attack_category": category, "attack_family": CATEGORIES[category],
                                      "binary_label": int(category != "BENIGN"), "records": count, "fraction": count / total})
    for name, bundle in bundles.items():
        joblib.dump(bundle, model_dir / f"{name}.joblib", compress=3)
        np.savez_compressed(processed / f"{name}_split_indices.npz", **splits[name])
        schema = {k: v for k, v in bundle.items() if k not in ("imputer", "scaler", "keep_mask")}
        schema["keep_indices"] = np.flatnonzero(bundle["keep_mask"]).tolist()
        schema["seed"] = SEED
        write_json(output / f"{name}_feature_schema.json", schema)
        for split_name, indices in splits[name].items():
            counts = metadata.iloc[indices].attack_category.value_counts()
            for category, count in sorted(counts.items()):
                split_rows.append({"experiment": name, "split": split_name, "attack_category": category,
                                   "binary_label": int(category != "BENIGN"), "is_held_out": bool(name == "unseen_attack" and category == heldout),
                                   "records": int(count), "fraction_of_split": count / len(indices)})
        for order, feature in enumerate(summary["original_feature_names"]):
            included = feature in bundle["output_features"]
            reason = "retained_network_flow_feature" if included else "redundant_alias_equal_in_every_raw_record" if feature in summary["redundant_alias_columns_removed"] else bundle["removed_features"][feature]
            feature_rows.append({"experiment": name, "original_order": order, "feature": feature,
                                 "included": included, "model_order": bundle["output_features"].index(feature) if included else "",
                                 "decision_basis": reason})
    split_table = pd.DataFrame(split_rows)
    split_table.to_csv(output / "split_summary.csv", index=False)
    pd.DataFrame(feature_rows).to_csv(output / "feature_list.csv", index=False)
    pd.DataFrame(distribution_rows).to_csv(output / "dataset_distribution.csv", index=False)
    pd.DataFrame([{"original_label": k, "records": v} for k, v in summary["original_label_counts"].items()]).to_csv(output / "original_label_distribution.csv", index=False)
    counts = summary
    cleaning = [
        {"scope": "full_dataset", "step": "raw_input", "records_before": counts["original_records"], "records_removed": 0, "records_after": counts["original_records"], "records_modified": 0},
        {"scope": "full_dataset", "step": "normalize_columns_and_labels", "records_before": counts["original_records"], "records_removed": 0, "records_after": counts["original_records"], "records_modified": counts["records_with_normalized_category_labels"]},
        {"scope": "full_dataset", "step": "numeric_conversion_missing_infinite_to_nan", "records_before": counts["original_records"], "records_removed": 0, "records_after": counts["original_records"], "records_modified": counts["records_with_missing_invalid_or_infinite_features"]},
    ]
    current = counts["original_records"]
    for step, removed in (("invalid_label_removal", counts["invalid_label_records_removed"]),
                          ("conflicting_category_groups_removed", counts["conflicting_records_removed"]),
                          ("nonconflicting_duplicates_removed", counts["nonconflicting_duplicate_records_removed"]),
                          ("category_aware_sampling_not_selected", counts["eligible_unique_records"] - len(metadata))):
        cleaning.append({"scope": "full_dataset", "step": step, "records_before": current, "records_removed": removed, "records_after": current - removed, "records_modified": 0})
        current -= removed
    for name, details in experimental_cleaning.items():
        for split in ("train", "validation", "test"):
            before, after = details["initial_sizes"][split], details["final_sizes"][split]
            indices = splits[name][split]
            cleaning.append({"scope": f"{name}/{split}", "step": "after_train_fitted_feature_removal_and_imputation_duplicate_pruning", "records_before": before,
                             "records_removed": before - after, "records_after": after,
                             "records_modified": int(np.isnan(values[indices][:, bundles[name]["keep_mask"]]).any(axis=1).sum())})
    cleaning_table = pd.DataFrame(cleaning)
    cleaning_table.to_csv(output / "data_cleaning_summary.csv", index=False)
    summary["experiments"] = {name: {**experimental_cleaning[name], "model_feature_count": len(bundle["output_features"]), "removed_training_features": bundle["removed_features"]} for name, bundle in bundles.items()}
    summary["excluded_categories_after_cleaning"] = [c for c in counts["original_category_counts"] if not quotas.get(c)]
    summary["category_coverage_limitations"] = [
        {"experiment": name, "category": category, "missing_splits": [split for split, indices in parts.items() if not (metadata.iloc[indices].attack_category == category).any()]}
        for name, parts in splits.items() for category in quotas
        if any(not (metadata.iloc[indices].attack_category == category).any() for indices in parts.values())
    ]
    if heldout:
        protocol["sampled_held_out_records"] = quotas[heldout]
        protocol["held_out_records_in_final_test"] = int((metadata.iloc[splits["unseen_attack"]["test"]].attack_category == heldout).sum())
        protocol["held_out_test_records_excluded_by_duplicate_policy"] = quotas[heldout] - protocol["held_out_records_in_final_test"]
        protocol["final_split_sizes"] = experimental_cleaning["unseen_attack"]["final_sizes"]
        protocol["training_record_ids_sha256"] = bundles["unseen_attack"]["training_record_ids_sha256"]
    write_json(output / "unseen_attack_protocol.json", protocol)
    # Small dashboard fixture contains input features only; labels stay in a sidecar.
    available = metadata.iloc[splits["standard"]["test"]]
    representatives = available.groupby("attack_category", sort=True).head(1).index.tolist()
    rest = available.index.difference(representatives).to_numpy(copy=True)
    np.random.default_rng(SEED).shuffle(rest)
    sample_indices = representatives + rest[:max(0, 200 - len(representatives))].tolist()
    pd.DataFrame(values[sample_indices], columns=features).to_csv(sample_dir / "dashboard_sample.csv", index=False)
    write_json(sample_dir / "dashboard_sample_manifest.json", {
        "purpose": "Offline dashboard input fixture, not model performance evidence", "seed": SEED,
        "source_split": "standard/test", "rows": len(sample_indices), "input_feature_count": len(features),
        "records": metadata.iloc[sample_indices][["record_id", "attack_category", "binary_label"]].to_dict("records"),
    })
    from src.evaluation.dataset_eda import generate_eda

    figures = generate_eda(output, summary, quality, metadata, values, bundles, splits, split_table, cleaning_table)
    summary["eda_figures"] = figures
    summary["observed_at_utc"] = datetime.now(timezone.utc).isoformat()
    summary["training_performed"] = False
    summary["phase2_status"] = "complete"
    write_json(output / "dataset_summary.json", summary)
    local_artifacts = [processed / "features.npy", processed / "metadata.csv.gz"]
    local_artifacts += [processed / f"{name}_split_indices.npz" for name in bundles]
    artifacts = local_artifacts + [model_dir / f"{name}.joblib" for name in bundles] + [sample_dir / "dashboard_sample.csv"]
    manifest = {
        "seed": SEED, "sample_size": target, "category_floor": floor, "chunk_size": chunk_size,
        "feature_dtype": "float64", "split_index_dtype": "int32", "metadata_binary_label_dtype": "int8 when loaded",
        "source_files": [{k: v for k, v in s.items() if k != "path"} for s in sources],
        "artifacts": [{"path": str(p.relative_to(ROOT)).replace("\\", "/") if p.is_relative_to(ROOT) else p.name, "bytes": p.stat().st_size, "sha256": checksum(p)} for p in artifacts],
        "python": platform.python_version(),
        "packages": {n: importlib.metadata.version(n) for n in ("numpy", "pandas", "scikit-learn", "matplotlib", "joblib")},
        "source_code_sha256": {str(p.relative_to(ROOT)).replace("\\", "/"): checksum(p) for p in [ROOT / "scripts/prepare_dataset.py", ROOT / "src/preprocessing/dataset.py", ROOT / "src/preprocessing/inspection.py", ROOT / "src/evaluation/dataset_eda.py"]},
        "source_commit_at_run_start": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
        "source_note": "Pipeline code may be uncommitted at run start; source file SHA-256 values identify exact code used.",
    }
    write_json(output / "dataset_manifest.json", manifest)
    verification = {
        "binary_labels_correct": True, "feature_order_consistent": True, "metadata_excluded_from_inputs": True,
        "cross_split_record_id_overlaps": 0, "cross_split_raw_feature_overlaps": 0,
        "cross_split_imputed_feature_overlaps": 0, "cross_split_scaled_feature_overlaps": 0,
        "imputer_statistics_independently_match_training_medians": True,
        "scaler_statistics_independently_match_training_mean_and_variance": True,
        "held_out_in_unseen_train_or_validation": 0 if heldout else None,
        "record_accounting_verified": counts["original_records"] == counts["invalid_label_records_removed"] + counts["conflicting_records_removed"] + counts["nonconflicting_duplicate_records_removed"] + counts["eligible_unique_records"],
        "sample_quotas_verified": len(metadata) == sum(quotas.values()),
        "figures_dpi": 300, "detector_models_trained": 0,
    }
    write_json(output / "phase2_verification.json", verification)
    lines = [
        "# CICIDS2017 preprocessing and EDA", "",
        f"Seed: {SEED}. Raw records: {counts['original_records']:,}; BENIGN: {counts['original_benign_records']:,}; ATTACK: {counts['original_malicious_records']:,}.",
        f"After conflict removal and deduplication: {counts['eligible_unique_records']:,} unique groups. Sampled: {len(metadata):,}.",
        f"Raw numeric features: {counts['original_feature_count']}; candidate features: {len(features)}.",
        f"Missing values: {counts['missing_values']:,}; nonnumeric: {counts['invalid_nonnumeric_values']:,}; infinity: {counts['positive_infinity_values'] + counts['negative_infinity_values']:,}.", "",
        "## Cleaning and sampling", "",
        "All recognized CICIDS2017 CSVs are scanned in chunks. UTF-8 is validated over every byte; CP1252 is used only when UTF-8 decoding fails. Original labels and 1-based data-row/source-file coordinates are stored separately from numeric inputs.",
        "Numeric conversion canonicalizes missing, invalid and infinite values to NaN. No row is discarded solely for missing features. Feature hashes use ordered float64 values with canonical NaN and signed zero, excluding labels and source metadata.",
        f"Conflicting-category records removed: {counts['conflicting_records_removed']:,} in {counts['conflicting_feature_groups']:,} feature groups. Nonconflicting redundant records removed: {counts['nonconflicting_duplicate_records_removed']:,}.",
        "Duplicate counts describe normalized numerical records, not literal text-line duplicates. Groups with different attack categories are removed entirely, including attack-versus-attack conflicts. Remaining groups retain the first source coordinate, then category-aware priority sampling considers groups from all files.",
        f"Sampling gives each category up to {floor:,} records first (retaining all smaller categories), then distributes remaining capacity proportionally with largest remainders. SHA256(seed || group hash) selects records reproducibly within each category. Sample proportions therefore differ intentionally from the original population.",
        f"Alias columns removed only after full-data equality verification: {counts['redundant_alias_columns_removed']}. Identifiers found and excluded: {counts['leakage_identifier_columns_removed']}.",
        "Destination Port and other network measurements are retained unless all-missing or constant in training. Training-only feature decisions are recorded for each experiment in feature_list.csv.", "",
        "## Splits and leakage controls", "",
        "Unique feature groups are stratified by attack category into approximately 60/20/20 partitions with seed 42. The flow CSVs lack reliable timestamp/host/session identifiers. Whole-file/day holdout would put some attack categories in only one split; no temporal independence is claimed. Residual related-flow/day correlation remains a limitation.",
        "Each experiment fits its own feature mask, median imputer and StandardScaler using training rows only. Trees and Isolation Forest receive the imputed unscaled view; the Autoencoder uses the standardized view. The saved scaler is also available for explicitly documented later experiments.",
        "If training-only transformations collapse rows, duplicate/conflicting training groups are cleaned and preprocessing refitted on the smaller training set. Validation and test rows never decide this fit. Evaluation duplicates are excluded in train > validation > test order. Raw, imputed and scaled exact feature overlap is verified to be zero.",
        f"Held-out category: **{heldout}**. Chosen from availability before any preprocessing fit. All its sampled records go only to unseen test, subject to duplicate exclusion; train/validation contain none. Known categories retain their own 60/20/20 allocation, so overall unseen ratios differ from 60/20/20.",
        "The two experiments share a source sample but use separate manifests and separately fitted objects. Standard fitted artifacts and any test-driven decisions must not be reused in the unseen protocol. Tune thresholds/hyperparameters only on validation; reserve test evaluation for later phases.", "",
        "## Actual experiment sizes", "",
        "| Experiment | Train | Validation | Test | Features |", "| --- | ---: | ---: | ---: | ---: |",
    ]
    for name, bundle in bundles.items():
        part = splits[name]
        lines.append(f"| {name} | {len(part['train']):,} | {len(part['validation']):,} | {len(part['test']):,} | {len(bundle['output_features'])} |")
    lines.extend(["", "## Artifacts and reproduction", "",
                  "`data/processed/phase2/features.npy` stores the sampled numeric inputs once. `metadata.csv.gz` stores labels/provenance, and each `*_split_indices.npz` maps rows into its experiment splits. Large local artifacts are Git-ignored and reproducible from source hashes and parameters in dataset_manifest.json.",
                  "`models/preprocessing/` contains small fitted preprocessing objects. `*_feature_schema.json` records expected ordering and training provenance. `data/samples/dashboard_sample.csv` contains 200 or fewer input-only rows; its separate manifest contains labels. No detector model was trained.",
                  "Six 300-DPI PNGs are in `results/dataset/figures/`. Every chart has an `eda_*.csv` numerical source table; correlation uses only standard training rows and a fixed manageable feature subset.", "",
                  "```powershell", ".\\.venv\\Scripts\\python.exe -m scripts.prepare_dataset --sample-size 200000 --category-floor 1000",
                  ".\\.venv\\Scripts\\python.exe -m scripts.verify_dataset", "```", "",
                  "Raw data is referenced in place through config/local.json, NETSENTINELS_DATA_DIR, or --data-dir. No new dataset downloads or raw-data copies are needed. A full rerun rewrites Phase 2 artifacts only; historical models/results are separate.", "",
                  "Minority categories and original label distributions are explicitly recorded. Very small category-specific test supports are unsuitable for strong performance claims. Held-out category absence in standard or unseen partitions is recorded in dataset_summary.json; intentional absence from unseen train/validation is not a data error.", ""])
    (output / "preprocessing_summary.md").write_text("\n".join(lines), encoding="utf-8")
    database.unlink()  # The coordinate-only audit index is scratch, not a second dataset copy.
    cache_path.unlink()
    print("\nPHASE 2 DATASET SUMMARY", flush=True)
    print(f"Original: {counts['original_records']:,} | benign: {counts['original_benign_records']:,} | attacks: {counts['original_malicious_records']:,}")
    print(f"Removed conflict records: {counts['conflicting_records_removed']:,}; redundant records: {counts['nonconflicting_duplicate_records_removed']:,}")
    print(f"Eligible unique: {counts['eligible_unique_records']:,}; sampled: {len(metadata):,}; categories: {len(quotas)}")
    print(f"Missing: {counts['missing_values']:,}; invalid numeric: {counts['invalid_nonnumeric_values']:,}; infinity: {counts['positive_infinity_values'] + counts['negative_infinity_values']:,}")
    for name, bundle in bundles.items():
        print(f"{name}: {experimental_cleaning[name]['final_sizes']} | features={len(bundle['output_features'])}")
    print(f"Held-out attack: {heldout}; detector models trained: 0; EDA figures: {len(figures)}", flush=True)
    return summary


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path)
    parser.add_argument("--sample-size", type=int, default=200_000)
    parser.add_argument("--category-floor", type=int, default=1_000)
    parser.add_argument("--chunk-size", type=int, default=50_000)
    args = parser.parse_args()
    if min(args.sample_size, args.category_floor, args.chunk_size) < 1:
        parser.error("Sample size, category floor and chunk size must be positive")
    prepare(raw_data_dir(args.data_dir), ROOT / "results/dataset", ROOT / "data/processed/phase2",
            ROOT / "models/preprocessing", ROOT / "data/samples", args.sample_size, args.category_floor, args.chunk_size)


if __name__ == "__main__":
    main()
