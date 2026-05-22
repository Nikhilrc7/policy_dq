from __future__ import annotations

import json

from policy_dq.api import summarize_report, validate
from policy_dq.models import Finding, ValidationReport, ValidationSummary
from policy_dq.reporters.markdown_report import render_markdown


def test_markdown_report_generation() -> None:
    report = ValidationReport(
        input_file="input.csv",
        rules_source="rules.yaml",
        summary=ValidationSummary(
            total_rows=1,
            total_rules=1,
            total_findings=1,
            by_severity={"info": 0, "warning": 0, "error": 1, "critical": 0},
            passed=False,
            threshold="error",
        ),
        findings=[
            Finding(
                rule_id="email_required",
                severity="error",
                row=1,
                field="email",
                message="email is required.",
                value="",
            )
        ],
    )
    markdown = render_markdown(report)
    assert "# Policy DQ Validation Report" in markdown
    assert "| 1 | email | error | email_required | email is required. |  |" in markdown


def test_severity_threshold_behavior(tmp_path) -> None:  # type: ignore[no-untyped-def]
    result = validate(
        "sample_data/customers_invalid.csv",
        "sample_rules/customer_rules.yaml",
        tmp_path,
        fail_severity="critical",
    )
    assert result.exit_code == 0
    assert result.report.summary.passed is True


def test_json_report_and_summarize(tmp_path) -> None:  # type: ignore[no-untyped-def]
    result = validate("sample_data/customers_valid.csv", "sample_rules/customer_rules.yaml", tmp_path)
    payload = json.loads(result.json_report_path.read_text(encoding="utf-8"))
    assert payload["summary"]["total_findings"] == 0
    summary = payload["summary"]
    expected = (
        f"Rows: {summary['total_rows']} | Rules: {summary['total_rules']} "
        f"| Findings: {summary['total_findings']}"
    )
    assert expected in summarize_report(result.json_report_path)
