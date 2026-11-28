"""Load verified Phase 2 splits; reuse standard objects and fit an isolated Phase 4 preprocessor."""

import hashlib
import json
from time import perf_counter

import joblib
import numpy as np
import pandas as pd

from src.paths import ROOT
from src.preprocessing.dataset import transform, fit_preprocessor, verify_experiment


def file_hash(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def ids_hash(ids):
    return hashlib.sha256("\n".join(map(str, ids)).encode()).hexdigest()


class StandardData:
    def __init__(self, experiment="standard"):
        if experiment not in ("standard", "unseen_attack"):
            raise ValueError(experiment)
        self.experiment = experiment
        manifest = json.loads((ROOT / "results/dataset/dataset_manifest.json").read_text())
        required = ["data/processed/phase2/features.npy", "data/processed/phase2/metadata.csv.gz",
                    f"data/processed/phase2/{experiment}_split_indices.npz", f"models/preprocessing/{experiment}.joblib"]
        lookup = {entry["path"]: entry for entry in manifest["artifacts"]}
        self.artifact_hashes = {}
        for name in required:
            actual = file_hash(ROOT / name)
            if actual != lookup[name]["sha256"]:
                raise ValueError(f"Prepared artifact changed: {name}")
            self.artifact_hashes[name] = actual
        self.values = np.load(ROOT / required[0], mmap_mode="r", allow_pickle=False)
        self.metadata = pd.read_csv(ROOT / required[1], dtype={"binary_label": "int8"})
        with np.load(ROOT / required[2], allow_pickle=False) as archive:
            self.indices = {name: archive[name] for name in archive.files}
        self.bundle = joblib.load(ROOT / required[3])
        self.preprocessing_path = required[3]
        if experiment == "unseen_attack":
            protocol = json.loads((ROOT / "results/dataset/unseen_attack_protocol.json").read_text())
            self.held_out_category = protocol["held_out_category"]
            for split in ("train", "validation"):
                assert not self.metadata.iloc[self.indices[split]].attack_category.eq(self.held_out_category).any()
            # Phase 4 explicitly fits a fresh object, exclusively on held-out-protocol training rows.
            destination = ROOT / "models/preprocessing/unseen_attack_phase4.joblib"
            evidence = ROOT / "results/unseen_attack/preprocessing_verification.json"
            if not destination.exists():
                fresh = fit_preprocessor(self.values, self.bundle["input_features"], self.indices["train"],
                                         self.metadata.record_id.to_numpy(), experiment)
                assert np.array_equal(fresh["keep_mask"], self.bundle["keep_mask"])
                assert np.allclose(fresh["imputer"].statistics_, self.bundle["imputer"].statistics_)
                assert np.allclose(fresh["scaler"].mean_, self.bundle["scaler"].mean_)
                assert np.allclose(fresh["scaler"].var_, self.bundle["scaler"].var_)
                verify_experiment(self.values, self.metadata, fresh, self.indices, self.held_out_category)
                joblib.dump(fresh, destination, compress=3)
                evidence.parent.mkdir(parents=True, exist_ok=True)
                evidence.write_text(json.dumps({"fresh_phase4_training_only_fit": True,
                    "held_out_category": self.held_out_category, "held_out_train_records": 0,
                    "held_out_validation_records": 0, "training_records": len(self.indices["train"]),
                    "training_record_ids_sha256": fresh["training_record_ids_sha256"],
                    "sha256": file_hash(destination), "matches_independent_phase2_statistics": True,
                    "cross_split_feature_overlap": 0}, indent=2) + "\n", encoding="utf-8")
            audit = json.loads(evidence.read_text())
            assert file_hash(destination) == audit["sha256"]
            self.bundle = joblib.load(destination)
            self.preprocessing_path = destination.relative_to(ROOT).as_posix()
            self.artifact_hashes[self.preprocessing_path] = audit["sha256"]
        self.feature_names = self.bundle["output_features"]
        self.split_hashes = {name: ids_hash(self.metadata.iloc[indices].record_id) for name, indices in self.indices.items()}
        if self.split_hashes["train"] != self.bundle["training_record_ids_sha256"]:
            raise ValueError("Preprocessor provenance does not match standard training records")

    def split(self, name, scaled=False):
        started = perf_counter()
        indices = self.indices[name]
        values = transform(self.values[indices], self.bundle, scaled=scaled)
        metadata = self.metadata.iloc[indices].reset_index(drop=True)
        if not np.isfinite(values).all():
            raise ValueError("Prepared inputs must be finite")
        return values, metadata.binary_label.to_numpy(dtype=np.int8), metadata, perf_counter() - started
