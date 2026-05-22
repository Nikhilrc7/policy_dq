"""Shared typed models for policy_dq."""

from __future__ import annotations

from dataclasses import dataclass, field as dataclass_field
from pathlib import Path
from typing import Any, Literal

Severity = Literal["info", "warning", "error", "critical"]
RuleType = Literal["required", "type", "regex", "range", "unique", "cross_field"]

SEVERITY_ORDER: dict[Severity, int] = {
    "info": 0,
    "warning": 1,
    "error": 2,
    "critical": 3,
}


@dataclass(frozen=True)
class Rule:
    id: str
    type: RuleType
    field: str | None = None
    severity: Severity = "error"
    message: str | None = None
    params: dict[str, Any] = dataclass_field(default_factory=dict)


@dataclass(frozen=True)
class Finding:
    rule_id: str
    severity: Severity
    row: int
    field: str | None
    message: str
    value: Any = None

    def sort_key(self) -> tuple[int, str, str]:
        return (self.row, self.field or "", self.rule_id)


@dataclass(frozen=True)
class ValidationSummary:
    total_rows: int
    total_rules: int
    total_findings: int
    by_severity: dict[Severity, int]
    passed: bool
    threshold: Severity


@dataclass(frozen=True)
class ValidationReport:
    input_file: str
    rules_source: str
    summary: ValidationSummary
    findings: list[Finding]


@dataclass(frozen=True)
class ValidationResult:
    report: ValidationReport
    json_report_path: Path
    markdown_report_path: Path
    exit_code: int
