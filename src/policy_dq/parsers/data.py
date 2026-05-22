"""CSV and JSON dataset parsing."""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any


def load_records(input_file: str | Path) -> list[dict[str, Any]]:
    path = Path(input_file)
    suffix = path.suffix.lower()
    if suffix == ".csv":
        return _load_csv(path)
    if suffix == ".json":
        return _load_json(path)
    raise ValueError(f"Unsupported input format '{path.suffix}'. Expected .csv or .json.")


def _load_csv(path: Path) -> list[dict[str, Any]]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        return [dict(row) for row in csv.DictReader(handle)]


def _load_json(path: Path) -> list[dict[str, Any]]:
    with path.open("r", encoding="utf-8") as handle:
        payload = json.load(handle)
    if isinstance(payload, list):
        records = payload
    elif isinstance(payload, dict) and isinstance(payload.get("records"), list):
        records = payload["records"]
    else:
        raise ValueError("JSON input must be an array of objects or an object with a 'records' array.")
    if not all(isinstance(item, dict) for item in records):
        raise ValueError("Each JSON record must be an object.")
    return records
