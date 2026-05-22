"""Markdown report rendering."""

from __future__ import annotations

from pathlib import Path

from policy_dq.models import ValidationReport


def render_markdown(report: ValidationReport) -> str:
    lines = [
        "# Policy DQ Validation Report",
        "",
        f"- Input file: `{report.input_file}`",
        f"- Rules source: `{report.rules_source}`",
        f"- Rows evaluated: {report.summary.total_rows}",
        f"- Rules evaluated: {report.summary.total_rules}",
        f"- Findings: {report.summary.total_findings}",
        f"- Passed threshold `{report.summary.threshold}`: {report.summary.passed}",
        "",
        "## Findings by Severity",
        "",
        "| Severity | Count |",
        "| --- | ---: |",
    ]
    for severity in ("critical", "error", "warning", "info"):
        lines.append(f"| {severity} | {report.summary.by_severity.get(severity, 0)} |")
    lines.extend(["", "## Findings", ""])
    if not report.findings:
        lines.append("No findings.")
    else:
        lines.extend(["| Row | Field | Severity | Rule | Message | Value |", "| ---: | --- | --- | --- | --- | --- |"])
        for finding in report.findings:
            lines.append(
                "| "
                f"{finding.row} | {finding.field or ''} | {finding.severity} | {finding.rule_id} | "
                f"{_escape(finding.message)} | {_escape(str(finding.value))} |"
            )
    return "\n".join(lines) + "\n"


def write_markdown_report(report: ValidationReport, output_dir: str | Path) -> Path:
    path = Path(output_dir) / "report.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(render_markdown(report), encoding="utf-8")
    return path


def _escape(value: str) -> str:
    return value.replace("|", "\\|").replace("\n", " ")
