"""Console summary formatting."""

from __future__ import annotations

from policy_dq.models import ValidationReport


def format_console_summary(report: ValidationReport) -> str:
    summary = report.summary
    return (
        f"Rows: {summary.total_rows} | Rules: {summary.total_rules} | "
        f"Findings: {summary.total_findings} | "
        f"critical={summary.by_severity.get('critical', 0)} "
        f"error={summary.by_severity.get('error', 0)} "
        f"warning={summary.by_severity.get('warning', 0)} "
        f"info={summary.by_severity.get('info', 0)} | "
        f"Passed threshold {summary.threshold}: {summary.passed}"
    )
