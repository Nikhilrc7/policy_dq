"""Public API for validation and report summarization."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from policy_dq.models import SEVERITY_ORDER, Severity, ValidationReport, ValidationResult, ValidationSummary
from policy_dq.parsers.data import load_records
from policy_dq.reporters.json_report import write_json_report
from policy_dq.reporters.markdown_report import write_markdown_report
from policy_dq.rules.loader import load_rules
from policy_dq.validators.engine import validate_records


def validate(
    input_file: str | Path,
    rules_source: str,
    output_dir: str | Path,
    fail_severity: Severity = "error",
) -> ValidationResult:
    records = load_records(input_file)
    rules = load_rules(rules_source)
    findings = validate_records(records, rules)
    failed = any(SEVERITY_ORDER[item.severity] >= SEVERITY_ORDER[fail_severity] for item in findings)
    report = ValidationReport(
        input_file=str(input_file),
        rules_source=rules_source,
        summary=ValidationSummary(
            total_rows=len(records),
            total_rules=len(rules),
            total_findings=len(findings),
            by_severity=_count_by_severity(findings),
            passed=not failed,
            threshold=fail_severity,
        ),
        findings=findings,
    )
    json_path = write_json_report(report, output_dir)
    markdown_path = write_markdown_report(report, output_dir)
    return ValidationResult(report=report, json_report_path=json_path, markdown_report_path=markdown_path, exit_code=1 if failed else 0)


def summarize_report(report_json: str | Path) -> str:
    with Path(report_json).open("r", encoding="utf-8") as handle:
        report: dict[str, Any] = json.load(handle)
    summary = report["summary"]
    by_severity = summary["by_severity"]
    return (
        f"Rows: {summary['total_rows']} | Rules: {summary['total_rules']} | "
        f"Findings: {summary['total_findings']} | "
        f"critical={by_severity.get('critical', 0)} "
        f"error={by_severity.get('error', 0)} "
        f"warning={by_severity.get('warning', 0)} "
        f"info={by_severity.get('info', 0)} | "
        f"Passed threshold {summary['threshold']}: {summary['passed']}"
    )


def _count_by_severity(findings: list[Any]) -> dict[Severity, int]:
    counts: dict[Severity, int] = {"info": 0, "warning": 0, "error": 0, "critical": 0}
    for finding in findings:
        counts[finding.severity] += 1
    return counts
