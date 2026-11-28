"""Independently verify persisted Phase 2 outputs without fitting detector models."""

import argparse
import hashlib
import json
import sys

import joblib
import numpy as np
import pandas as pd
from PIL import Image

from src.paths import ROOT, raw_data_dir
from src.preprocessing.dataset import verify_experiment
from src.preprocessing.inspection import source_manifest


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-raw", action="store_true", help="Rehash all raw input files too")
    args = parser.parse_args()
    output = ROOT / "results/dataset"
    processed = ROOT / "data/processed/phase2"
    summary = json.loads((output / "dataset_summary.json").read_text())
    manifest = json.loads((output / "dataset_manifest.json").read_text())
    protocol = json.loads((output / "unseen_attack_protocol.json").read_text())
    for artifact in manifest["artifacts"]:
        path = ROOT / artifact["path"]
        assert path.stat().st_size == artifact["bytes"], artifact["path"]
        with path.open("rb") as handle:
            assert hashlib.file_digest(handle, "sha256").hexdigest() == artifact["sha256"], artifact["path"]
    for name, digest in manifest["source_code_sha256"].items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest, f"Pipeline code changed since preparation: {name}"
    if args.check_raw:
        actual = [{k: v for k, v in s.items() if k != "path"} for s in source_manifest(raw_data_dir())]
        assert actual == manifest["source_files"], "Raw files changed"
    values = np.load(processed / "features.npy", mmap_mode="r", allow_pickle=False)
    metadata = pd.read_csv(processed / "metadata.csv.gz", dtype={"binary_label": "int8"})
    assert len(values) == len(metadata) == summary["sampled_records"]
    assert values.shape[1] == summary["candidate_feature_count"]
    assert metadata.record_id.is_unique and metadata.feature_group_sha256.is_unique
    assert summary["original_records"] == sum(f["records"] for f in summary["files"])
    assert summary["original_records"] == summary["original_benign_records"] + summary["original_malicious_records"] + summary["invalid_label_records_removed"]
    assert summary["original_records"] == summary["invalid_label_records_removed"] + summary["conflicting_records_removed"] + summary["nonconflicting_duplicate_records_removed"] + summary["eligible_unique_records"]
    distribution = pd.read_csv(output / "dataset_distribution.csv")
    for stage, key in (("original", "original_category_counts"), ("eligible_unique", "eligible_category_counts"), ("sampled", "sampled_category_counts")):
        recorded = distribution[distribution.stage == stage].set_index("attack_category").records.to_dict()
        assert recorded == summary[key]
    assert metadata.attack_category.value_counts().to_dict() == summary["sampled_category_counts"]
    quality = pd.read_csv(output / "feature_quality.csv")
    for col, key in (("missing", "missing_values"), ("invalid_nonnumeric", "invalid_nonnumeric_values"),
                     ("positive_infinity", "positive_infinity_values"), ("negative_infinity", "negative_infinity_values")):
        assert int(quality[col].sum()) == summary[key]
    cleaning = pd.read_csv(output / "data_cleaning_summary.csv")
    assert (cleaning.records_before - cleaning.records_removed == cleaning.records_after).all()
    feature_list = pd.read_csv(output / "feature_list.csv")
    split_summary = pd.read_csv(output / "split_summary.csv")
    for experiment in summary["experiments"]:
        bundle = joblib.load(ROOT / "models/preprocessing" / f"{experiment}.joblib")
        with np.load(processed / f"{experiment}_split_indices.npz", allow_pickle=False) as archive:
            parts = {name: archive[name] for name in archive.files}
        heldout = protocol["held_out_category"] if experiment == "unseen_attack" else None
        assert verify_experiment(values, metadata, bundle, parts, heldout)
        schema = json.loads((output / f"{experiment}_feature_schema.json").read_text())
        assert schema["input_features"] == summary["candidate_feature_names"] == bundle["input_features"]
        assert schema["output_features"] == bundle["output_features"]
        decisions = feature_list[(feature_list.experiment == experiment) & feature_list.included]
        assert decisions.sort_values("model_order").feature.tolist() == bundle["output_features"]
        for name, indices in parts.items():
            expected = split_summary[(split_summary.experiment == experiment) & (split_summary.split == name)].set_index("attack_category").records.to_dict()
            assert metadata.iloc[indices].attack_category.value_counts().to_dict() == expected
        print(f"PASS {experiment}: sizes={ {k: len(v) for k, v in parts.items()} }; features={len(bundle['output_features'])}; train-only statistics and zero cross-split overlap", flush=True)
    for figure in summary["eda_figures"]:
        with Image.open(output / figure) as image:
            assert image.format == "PNG" and all(abs(d - 300) < .1 for d in image.info["dpi"])
    assert len(summary["eda_figures"]) == 6
    sample = pd.read_csv(ROOT / "data/samples/dashboard_sample.csv")
    assert sample.columns.tolist() == summary["candidate_feature_names"]
    sample_manifest = json.loads((ROOT / "data/samples/dashboard_sample_manifest.json").read_text())
    assert len(sample) == sample_manifest["rows"] <= 200
    assert not set(sample.columns) & {"Label", "binary_label", "attack_category", "source_file", "original_label"}
    print(f"PASS artifacts, source-code hashes, accounting, category counts, schema, sample CSV and six 300-DPI figures. Raw hashes checked: {args.check_raw}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
