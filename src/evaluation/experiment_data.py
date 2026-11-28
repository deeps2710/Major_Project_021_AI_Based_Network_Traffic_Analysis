"""Read verified Phase 2 standard splits without refitting preprocessing."""

import hashlib
import json
from time import perf_counter

import joblib
import numpy as np
import pandas as pd

from src.paths import ROOT
from src.preprocessing.dataset import transform


def file_hash(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def ids_hash(ids):
    return hashlib.sha256("\n".join(map(str, ids)).encode()).hexdigest()


class StandardData:
    def __init__(self):
        manifest = json.loads((ROOT / "results/dataset/dataset_manifest.json").read_text())
        required = ["data/processed/phase2/features.npy", "data/processed/phase2/metadata.csv.gz",
                    "data/processed/phase2/standard_split_indices.npz", "models/preprocessing/standard.joblib"]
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
