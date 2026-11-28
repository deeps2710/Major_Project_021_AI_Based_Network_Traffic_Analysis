"""Inventory CSV availability without loading whole datasets or training models.

Run from the repository: python -m scripts.inspect_data --sha256
"""

import argparse
import csv
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from src.paths import ROOT, raw_data_dir


def inspect_file(path, base, checksum=False):
    record = {"file": path.relative_to(base).as_posix(), "bytes": path.stat().st_size, "preview_rows": 0}
    try:
        with path.open(encoding="utf-8-sig", errors="replace", newline="") as handle:
            reader = csv.reader(handle)
            columns = [" ".join(c.strip().split()) for c in next(reader)]
            record["column_count"] = len(columns)
            record["columns"] = columns
            record["duplicate_columns"] = sorted({c for c in columns if columns.count(c) > 1})
            label_indices = [i for i, c in enumerate(columns) if c.lower() == "label"]
            record["label_column_present"] = bool(label_indices)
            labels = set()
            for _, row in zip(range(5), reader):
                record["preview_rows"] += 1
                if label_indices and len(row) > label_indices[0]:
                    labels.add(row[label_indices[0]].strip())
            record["preview_labels_only"] = sorted(labels)
        if checksum:
            with path.open("rb") as handle:
                record["sha256"] = hashlib.file_digest(handle, "sha256").hexdigest()
    except (OSError, csv.Error, StopIteration) as exc:
        record["error"] = str(exc) or "Empty file"
    return record


def main():
    # Windows redirected stdout may default to cp1252; repository paths can be CJK.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, help="Override configured raw CSV folder")
    parser.add_argument("--sha256", action="store_true", help="Hash full files in bounded memory")
    parser.add_argument("--output", type=Path, help="Write JSON; relative paths use repository root")
    args = parser.parse_args()
    base = raw_data_dir(args.data_dir)
    files = sorted(p for p in base.rglob("*") if p.is_file() and p.suffix.lower() == ".csv")
    records = [inspect_file(p, base, args.sha256) for p in files]
    report = {
        "observed_at_utc": datetime.now(timezone.utc).isoformat(),
        "data_location": "Configured raw data directory; machine path is not stored in this report",
        "file_count": len(records),
        "total_bytes": sum(r["bytes"] for r in records),
        "method": "Header and at most five rows per file; optional full-file SHA-256. No full row counts or class-distribution analysis.",
        "preview_encoding": "utf-8-sig with replacement for undecodable preview characters",
        "files": records,
    }
    if args.output:
        output = args.output if args.output.is_absolute() else ROOT / args.output
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"Raw data: {base}")
    print(f"CSV files: {len(records)} | Bytes: {report['total_bytes']:,}")
    for record in records:
        print(f"{record['file']}: {record['bytes']:,} bytes; columns={record.get('column_count', 0)}; Label={record.get('label_column_present', False)}")
        if "error" in record:
            print(f"  ERROR: {record['error']}")
    if not records:
        print("No raw CSVs found. Configure config/local.json or NETSENTINELS_DATA_DIR; see data/README.md.")
    return 0 if records and all("error" not in r and r.get("label_column_present") for r in records) else 1


if __name__ == "__main__":
    raise SystemExit(main())
