"""Repository-relative paths with an optional external raw-data location."""

import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def raw_data_dir(override=None):
    """Resolve CLI > environment > ignored local config > data/raw.

    Relative paths use the repository root, never the shell's working directory.
    This permits an existing large dataset to remain outside the checkout.
    """
    value = override or os.environ.get("NETSENTINELS_DATA_DIR")
    config_path = ROOT / "config" / "local.json"
    if not value and config_path.is_file():
        with config_path.open(encoding="utf-8") as handle:
            value = json.load(handle).get("raw_data_dir")
    path = Path(value).expanduser() if value else ROOT / "data" / "raw"
    return (path if path.is_absolute() else ROOT / path).resolve()
