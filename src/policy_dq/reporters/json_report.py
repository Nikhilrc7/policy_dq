"""JSON report serialization."""

from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path

from policy_dq.models import ValidationReport


def write_json_report(report: ValidationReport, output_dir: str | Path) -> Path:
    path = Path(output_dir) / "report.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        json.dump(asdict(report), handle, indent=2, sort_keys=True, default=str)
        handle.write("\n")
    return path
