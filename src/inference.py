"""Read-only offline inference using the frozen standard-experiment artifacts."""
from __future__ import annotations

import csv
import io
import json
from dataclasses import dataclass
from time import perf_counter

import joblib
import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from src.paths import ROOT
from src.models.individual import DISPLAY as INDIVIDUALS, threat_scores
from src.models.hybrid import DISPLAY as HYBRID_NAMES, HYBRIDS, fusion_score
from src.preprocessing.dataset import CATEGORIES, normalize_category, normalize_column, transform
from src.evaluation.metrics import binary_metrics

MODELS = {**INDIVIDUALS, **HYBRID_NAMES}
MAX_BYTES = 20 * 1024 * 1024
MAX_ROWS = 50_000
MAX_COLUMNS = 150


class InputError(ValueError):
    """An actionable CSV validation error."""


class ArtifactError(RuntimeError):
    """A missing or incompatible local research artifact."""


def require_file(path):
    if not path.is_file():
        raise ArtifactError(f"Missing artifact: {path.relative_to(ROOT)}. Restore this file from the completed research workspace. Large fitted models are local and excluded from Git; the dashboard never trains replacements.")
    return path


def read_json(path):
    return json.loads(require_file(path).read_text(encoding="utf-8"))


def result_dir(model):
    if model not in MODELS:
        raise ValueError("Unknown model configuration")
    return ROOT / "results" / ("hybrid" if model in HYBRIDS else "individual") / model


def score_description(model):
    if model in HYBRIDS:
        return "Weighted fusion score; not a probability or confidence percentage"
    if model == "isolation_forest":
        return "Anomaly score (negative score_samples); higher is more suspicious"
    if model == "autoencoder":
        return "Mean squared reconstruction error; higher is more suspicious"
    return "Model-estimated attack probability; not independently calibrated"


def artifact_paths(model):
    root = result_dir(model)
    components = HYBRIDS.get(model, (model,))
    return [ROOT / "models/preprocessing/standard.joblib",
            ROOT / "results/dataset/standard_feature_schema.json",
            root / ("frozen_configuration.json" if model in HYBRIDS else "frozen_threshold.json"),
            *[ROOT / "models/individual" / name / "model.joblib" for name in components]]


def artifact_signature(paths):
    """Invalidate caches when artifacts change; validate existence even on cache hits."""
    return tuple((str(require_file(p)), p.stat().st_mtime_ns, p.stat().st_size) for p in paths)


@dataclass
class Detector:
    name: str
    bundle: dict
    components: dict
    configuration: dict
    threshold: float


def load_detector(model):
    paths = artifact_paths(model)
    for path in paths:
        require_file(path)
    try:
        bundle = joblib.load(paths[0])
        schema = read_json(paths[1])
        if bundle["experiment"] != "standard" or bundle["input_features"] != schema["input_features"]:
            raise ValueError("Preprocessor does not match the standard input schema")
        frozen = read_json(paths[2])
        config = frozen["configurations"][frozen["selected_configuration"]] if model in HYBRIDS else frozen
        components = {name: joblib.load(path) for name, path in zip(HYBRIDS.get(model, (model,)), paths[3:])}
        if any(m.n_features_in_ != len(bundle["output_features"]) for m in components.values()):
            raise ValueError("Model feature count does not match the fitted preprocessor")
        return Detector(model, bundle, components, config, float(config["selected_threshold"]))
    except (ValueError, KeyError, OSError, ImportError) as exc:
        raise ArtifactError(f"Cannot load {MODELS[model]}: {exc}. Restore compatible standard artifacts and the pinned Python environment.") from exc


@dataclass
class ValidatedCSV:
    frame: pd.DataFrame
    values: np.ndarray
    labels: np.ndarray | None
    notes: list[str]


def validate_csv(content: bytes, features: list[str]) -> ValidatedCSV:
    if not content or len(content) > MAX_BYTES:
        raise InputError("Provide a nonempty CSV of at most 20 MiB.")
    try:
        text = content.decode("utf-8-sig")
        if "\x00" in text:
            raise InputError("The file contains binary/null bytes; provide UTF-8 CSV text.")
        headers = [normalize_column(h) for h in next(csv.reader(io.StringIO(text)))]
        if len(headers) > MAX_COLUMNS:
            raise InputError(f"At most {MAX_COLUMNS} columns are supported.")
        if len(set(headers)) != len(headers) or not all(headers):
            raise InputError("Column names must be nonempty and unique after whitespace normalization.")
        missing = [f for f in features if f not in headers]
        if missing:
            raise InputError("Missing required features: " + ", ".join(missing))
        # Check widths before pandas can silently infer an index from malformed CSV.
        count = 0
        for row in csv.reader(io.StringIO(text)):
            if not row:
                continue
            if len(row) != len(headers):
                raise InputError(f"CSV row {count + 1} has {len(row)} fields; expected {len(headers)}.")
            count += 1
            if count > MAX_ROWS + 1:
                raise InputError(f"At most {MAX_ROWS:,} data records are supported; split the file into smaller CSVs.")
        frame = pd.read_csv(io.StringIO(text), nrows=MAX_ROWS + 1)
        frame.columns = headers
    except (UnicodeError, pd.errors.ParserError, pd.errors.EmptyDataError, csv.Error, StopIteration) as exc:
        raise InputError("Unable to read CSV. Use UTF-8 text, comma separators and a header row.") from exc
    if frame.empty:
        raise InputError("The CSV has no data records.")
    notes = []
    extras = [h for h in headers if h not in features]
    if extras:
        notes.append("Extra columns are preserved in downloads but excluded from model inputs: " + ", ".join(extras))
    numeric = frame[features].apply(pd.to_numeric, errors="coerce").astype("float64")
    blank = frame[features].isna() | frame[features].astype(str).apply(lambda col: col.str.strip().eq(""))
    invalid = numeric.isna() & ~blank
    if invalid.any().any():
        bad = invalid.columns[invalid.any()].tolist()
        raise InputError("Nonnumeric feature values in: " + ", ".join(bad) + ". Correct these cells before analysis; blank/NaN/infinite cells use saved training medians.")
    values = numeric.to_numpy(copy=True)
    missing_count, infinite_count = int(np.isnan(values).sum()), int(np.isinf(values).sum())
    values[~np.isfinite(values)] = np.nan
    if np.any(np.isnan(values).all(axis=1)):
        raise InputError("One or more records have no finite feature values. Remove or correct these records.")
    if missing_count or infinite_count:
        notes.append(f"{missing_count:,} missing and {infinite_count:,} infinite cells use training-fitted medians on retained features; no statistics are fitted to this upload.")
    if np.any(np.abs(values[np.isfinite(values)]) > np.finfo(np.float32).max):
        raise InputError("Feature magnitudes exceed the trained tree models' supported numeric range.")
    notes.append(f"Reordered {len(features)} input features to the saved schema; the fitted pipeline retains 69 model features.")
    candidates = [h for h in headers if h.casefold() in {"label", "binary_label", "actual_binary_label", "attack_category", "original_attack_category"}]
    labels = None
    if candidates:
        mapped = []
        lookup = {k.casefold(): int(k != "BENIGN") for k in CATEGORIES}
        lookup.update({"0": 0, "0.0": 0, "1": 1, "1.0": 1, "attack": 1, "malicious": 1})
        for column in candidates:
            encoded = frame[column].map(lambda v: lookup.get(normalize_category(v).casefold()))
            if encoded.isna().any():
                notes.append(f"Unrecognized or missing labels in {column}; uploaded-data evaluation is unavailable.")
                break
            mapped.append(encoded.to_numpy(dtype=int))
        else:
            if all(np.array_equal(mapped[0], a) for a in mapped[1:]):
                labels = mapped[0]
            else:
                notes.append("Supplied label columns disagree; uploaded-data evaluation is unavailable.")
    return ValidatedCSV(frame, values, labels, notes)


def predict(validated: ValidatedCSV, detector: Detector):
    start = perf_counter()
    parts = []
    with threadpool_limits(limits=4):
        for offset in range(0, len(validated.values), 4096):
            values = validated.values[offset:offset + 4096]
            imputed = transform(values, detector.bundle)
            scores = {}
            for name, model in detector.components.items():
                inputs = detector.bundle["scaler"].transform(imputed) if name == "autoencoder" else imputed
                scores[name] = threat_scores(name, model, inputs)
            if detector.name in HYBRIDS:
                a, b = HYBRIDS[detector.name]
                combined = fusion_score(scores[a], scores[b], detector.configuration)
            else:
                combined = scores[detector.name]
            if not np.isfinite(combined).all():
                raise InputError("The model produced nonfinite scores. Check extreme feature values and units.")
            parts.append(combined)
    scores = np.concatenate(parts)
    elapsed = perf_counter() - start
    predicted = (scores >= detector.threshold).astype(int)
    output = pd.DataFrame({"row_number": np.arange(1, len(scores) + 1),
                           "predicted_label": np.where(predicted == 1, "Malicious", "Benign"),
                           "predicted_binary_label": predicted, "model_score": scores,
                           "threshold": detector.threshold, "model": detector.name})
    # Prefix every source field to avoid collisions with computed result columns.
    output = pd.concat([output, validated.frame.add_prefix("input:").reset_index(drop=True)], axis=1)
    metrics = binary_metrics(validated.labels, scores, detector.threshold) if validated.labels is not None else None
    return output, metrics, elapsed


def prediction_csv(output):
    """UTF-8 CSV in memory; text cells cannot become spreadsheet formulas."""
    safe = output.copy()
    for col in safe.select_dtypes(include=["object", "str", "string"]).columns:
        safe[col] = safe[col].map(lambda v: "'" + v if isinstance(v, str) and v.lstrip().startswith(("=", "+", "-", "@")) else v)
    return safe.to_csv(index=False, float_format="%.17g").encode("utf-8-sig")
