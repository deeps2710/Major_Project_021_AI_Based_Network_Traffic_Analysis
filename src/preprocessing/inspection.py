"""Bounded-memory full-data audit and deterministic category-aware sampling."""

from __future__ import annotations

import codecs
import hashlib
import json
import sqlite3
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd

from src.preprocessing.dataset import (
    CATEGORIES, FILES, IDENTIFIERS, SEED, fingerprints, normalize_category,
    normalize_column, numeric_frame, sample_quotas,
)


def source_manifest(data_dir):
    sources = []
    for name in FILES:
        matches = list(Path(data_dir).rglob(name))
        if len(matches) > 1:
            raise ValueError(f"Multiple copies of {name} under raw data path; select one input directory")
        if not matches:
            continue
        path = matches[0]
        digest = hashlib.sha256()
        decoder = codecs.getincrementaldecoder("utf-8-sig")("strict")
        valid_utf8 = True
        with path.open("rb") as handle:
            while block := handle.read(1024 * 1024):
                digest.update(block)
                if valid_utf8:
                    try:
                        decoder.decode(block)
                    except UnicodeDecodeError:
                        valid_utf8 = False
        if valid_utf8:
            try:
                decoder.decode(b"", final=True)
            except UnicodeDecodeError:
                valid_utf8 = False
        sources.append({"file": name, "path": path, "bytes": path.stat().st_size,
                        "sha256": digest.hexdigest(), "encoding": "utf-8-sig" if valid_utf8 else "cp1252"})
    if not sources:
        raise FileNotFoundError("No recognized CICIDS2017 MachineLearningCSV files found")
    return sources


def read_chunks(source, chunk_size):
    return pd.read_csv(source["path"], dtype=str, chunksize=chunk_size,
                       encoding=source["encoding"], low_memory=False, on_bad_lines="error")


def inspect_all(sources, database_path, chunk_size=50_000):
    """Disk-backed duplicate groups retain coordinates, not a second raw dataset."""
    database_path = Path(database_path)
    if database_path.exists():
        database_path.unlink()
    connection = sqlite3.connect(database_path)
    connection.execute("PRAGMA journal_mode=OFF")
    connection.execute("PRAGMA synchronous=OFF")
    # A bounded 512 MiB page cache avoids random disk reads for this ~0.9 GB CSV
    # collection while remaining well within the target machine's 16 GB RAM.
    connection.execute("PRAGMA cache_size=-524288")
    connection.execute("PRAGMA temp_store=MEMORY")
    connection.execute("""CREATE TABLE records (
        fingerprint BLOB, category TEXT, occurrences INTEGER, source_index INTEGER,
        source_row INTEGER, original_label TEXT, priority BLOB,
        PRIMARY KEY (fingerprint, category)) WITHOUT ROWID""")
    statement = """INSERT INTO records VALUES (?, ?, 1, ?, ?, ?, ?)
        ON CONFLICT(fingerprint, category) DO UPDATE SET occurrences=occurrences+1"""
    expected = None
    quality_parts = []
    category_counts, original_label_counts = Counter(), Counter()
    total_rows = invalid_labels = modified_rows = normalized_label_rows = 0
    alias_equal = True
    excluded_identifiers = []
    file_summaries = []
    for source_index, source in enumerate(sources):
        file_count, file_labels, file_invalid, file_modified = 0, Counter(), 0, 0
        for chunk in read_chunks(source, chunk_size):
            chunk.columns = [normalize_column(n) for n in chunk.columns]
            if len(set(chunk.columns)) != len(chunk.columns):
                raise ValueError(f"Ambiguous normalized headers in {source['file']}")
            label_names = [n for n in chunk.columns if n.lower() == "label"]
            if len(label_names) != 1:
                raise ValueError(f"Expected one Label column in {source['file']}")
            names = [n for n in chunk.columns if n != label_names[0] and n.lower() not in IDENTIFIERS]
            identifiers = [n for n in chunk.columns if n.lower() in IDENTIFIERS]
            if expected is None:
                expected = names
                excluded_identifiers = identifiers
            if set(names) != set(expected):
                raise ValueError(f"Feature schema differs in {source['file']}; inspect before combining")
            names = expected
            values, quality, affected = numeric_frame(chunk, names)
            quality["source_file"] = source["file"]
            quality_parts.append(quality)
            if "Fwd Header Length.1" in names and "Fwd Header Length" in names:
                a, b = values[:, names.index("Fwd Header Length")], values[:, names.index("Fwd Header Length.1")]
                alias_equal &= bool(np.all((a == b) | (np.isnan(a) & np.isnan(b))))
            raw_labels = chunk[label_names[0]].fillna("").astype(str).to_numpy()
            label_mapping = {v: normalize_category(v) for v in set(raw_labels)}
            categories = np.asarray([label_mapping[v] for v in raw_labels])
            normalized_label_rows += int(np.sum(raw_labels != categories))
            valid = np.asarray([bool(v) and v.lower() != "nan" for v in categories])
            unknown = set(categories[valid]) - CATEGORIES.keys()
            if unknown:
                raise ValueError(f"Unrecognized labels in {source['file']}: {sorted(unknown)}")
            hashes = fingerprints(values[valid])
            indices = np.flatnonzero(valid)
            entries = [
                (h, str(categories[i]), source_index, file_count + int(i) + 1,
                 str(raw_labels[i]), hashlib.sha256(SEED.to_bytes(4, "little") + h).digest())
                for i, h in zip(indices, hashes)
            ]
            entries.sort(key=lambda row: (row[0], row[1]))
            connection.executemany(statement, entries)
            category_counts.update(categories[valid].tolist())
            original_label_counts.update(raw_labels[valid].tolist())
            file_labels.update(categories[valid].tolist())
            file_invalid += int((~valid).sum())
            file_modified += int(affected.sum())
            file_count += len(chunk)
        total_rows += file_count
        invalid_labels += file_invalid
        modified_rows += file_modified
        summary = {k: v for k, v in source.items() if k != "path"}
        summary.update(records=file_count, benign_records=file_labels["BENIGN"],
                       malicious_records=sum(file_labels.values()) - file_labels["BENIGN"],
                       invalid_label_records=file_invalid, records_with_missing_invalid_or_infinite_features=file_modified,
                       category_counts=dict(sorted(file_labels.items())), numeric_feature_count=len(expected),
                       excluded_identifier_columns=identifiers)
        file_summaries.append(summary)
        connection.commit()
        print(f"Inspected {source['file']}: {file_count:,} records", flush=True)
    quality = pd.concat(quality_parts).groupby(["source_file", "feature"], sort=True, as_index=False).sum(numeric_only=True)
    connection.execute("CREATE TABLE conflicts AS SELECT fingerprint FROM records GROUP BY fingerprint HAVING COUNT(*) > 1")
    connection.execute("CREATE UNIQUE INDEX conflict_hash ON conflicts(fingerprint)")
    # A fingerprint with contradictory attack categories is excluded entirely,
    # even if both categories share the same binary ATTACK label.
    conflict_groups = connection.execute("SELECT COUNT(*) FROM conflicts").fetchone()[0]
    conflict_rows = connection.execute("SELECT COALESCE(SUM(occurrences),0) FROM records WHERE fingerprint IN (SELECT fingerprint FROM conflicts)").fetchone()[0]
    labeled_duplicates = connection.execute("SELECT COALESCE(SUM(occurrences-1),0) FROM records").fetchone()[0]
    connection.execute("""CREATE TABLE eligible AS SELECT * FROM records
        WHERE fingerprint NOT IN (SELECT fingerprint FROM conflicts)""")
    connection.execute("CREATE INDEX eligible_category_priority ON eligible(category, priority, fingerprint)")
    unique_counts = dict(connection.execute("SELECT category,COUNT(*) FROM eligible GROUP BY category"))
    conflict_counts = dict(connection.execute("SELECT category,SUM(occurrences) FROM records WHERE fingerprint IN (SELECT fingerprint FROM conflicts) GROUP BY category"))
    duplicate_removals = connection.execute("SELECT COALESCE(SUM(occurrences-1),0) FROM eligible").fetchone()[0]
    connection.commit()
    aliases = ["Fwd Header Length.1"] if alias_equal and "Fwd Header Length.1" in expected and "Fwd Header Length" in expected else []
    summary = {
        "source": "Locally available CICIDS2017 MachineLearningCSV files; no publisher checksum verification",
        "seed": SEED, "files": file_summaries, "missing_expected_files": sorted(set(FILES) - {s['file'] for s in sources}),
        "original_records": total_rows, "original_feature_count": len(expected), "original_feature_names": expected,
        "original_category_counts": dict(sorted(category_counts.items())), "original_label_counts": dict(sorted(original_label_counts.items())),
        "original_benign_records": category_counts["BENIGN"], "original_malicious_records": sum(category_counts.values()) - category_counts["BENIGN"],
        "invalid_label_records_removed": invalid_labels, "records_with_missing_invalid_or_infinite_features": modified_rows,
        "records_with_normalized_category_labels": normalized_label_rows,
        "duplicate_definition": "Equal ordered float64 numeric feature vectors after numeric conversion and NaN/infinity normalization; same normalized category for labeled duplicates. Not literal CSV byte duplicates.",
        "normalized_labeled_duplicate_records": labeled_duplicates,
        "conflicting_feature_groups": conflict_groups, "conflicting_records_removed": conflict_rows,
        "conflicting_records_by_category": conflict_counts, "nonconflicting_duplicate_records_removed": duplicate_removals,
        "eligible_unique_records": sum(unique_counts.values()), "eligible_category_counts": unique_counts,
        "redundant_alias_columns_removed": aliases, "leakage_identifier_columns_removed": excluded_identifiers,
        "missing_values": int(quality["missing"].sum()), "invalid_nonnumeric_values": int(quality["invalid_nonnumeric"].sum()),
        "positive_infinity_values": int(quality["positive_infinity"].sum()), "negative_infinity_values": int(quality["negative_infinity"].sum()),
    }
    assert total_rows == invalid_labels + conflict_rows + duplicate_removals + sum(unique_counts.values())
    return connection, summary, quality


def select_and_load(connection, sources, summary, target=200_000, category_floor=1_000, chunk_size=50_000):
    quotas = sample_quotas(summary["eligible_category_counts"], target, category_floor)
    selected = []
    for category, quota in quotas.items():
        rows = connection.execute("""SELECT fingerprint,category,source_index,source_row,original_label
            FROM eligible WHERE category=? ORDER BY priority,fingerprint LIMIT ?""", (category, quota)).fetchall()
        selected.extend(rows)
    selected.sort(key=lambda r: (r[2], r[3]))
    names = summary["original_feature_names"]
    features = [n for n in names if n not in summary["redundant_alias_columns_removed"]]
    keep = [names.index(n) for n in features]
    values = np.empty((len(selected), len(features)), dtype=np.float64)
    metadata = []
    selected_by_source = {}
    for output_row, (fingerprint, category, source_index, source_row, raw_label) in enumerate(selected):
        selected_by_source.setdefault(source_index, {})[source_row] = (output_row, fingerprint)
        filename = sources[source_index]["file"]
        metadata.append({"record_id": f"{filename}:{source_row}", "source_file": filename,
                         "source_row": source_row, "original_label": raw_label,
                         "attack_category": category, "attack_family": CATEGORIES[category],
                         "binary_label": int(category != "BENIGN"), "feature_group_sha256": fingerprint.hex()})
    loaded = 0
    for source_index, source in enumerate(sources):
        wanted = selected_by_source.get(source_index, {})
        offset = 0
        for chunk in read_chunks(source, chunk_size):
            rows = [(i, wanted[offset + i + 1]) for i in range(len(chunk)) if offset + i + 1 in wanted]
            if rows:
                chunk.columns = [normalize_column(n) for n in chunk.columns]
                numeric, _, _ = numeric_frame(chunk.iloc[[r[0] for r in rows]], names)
                hashes = fingerprints(numeric)
                for position, (_, (destination, expected_hash)) in enumerate(rows):
                    if hashes[position] != expected_hash:
                        raise RuntimeError("Source changed between inspection and sampling")
                    values[destination] = numeric[position, keep]
                loaded += len(rows)
            offset += len(chunk)
        print(f"Loaded sample rows from {source['file']}", flush=True)
    assert loaded == len(selected)
    assert len(set(fingerprints(values))) == len(values), "Alias removal unexpectedly merged groups"
    return values, pd.DataFrame(metadata), features, quotas
