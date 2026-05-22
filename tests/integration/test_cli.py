from __future__ import annotations

import json

from policy_dq.cli import main


def test_cli_validation_success_for_valid_csv(tmp_path, capsys) -> None:  # type: ignore[no-untyped-def]
    exit_code = main(
        [
            "validate",
            "sample_data/customers_valid.csv",
            "--rules",
            "sample_rules/customer_rules.yaml",
            "--output-dir",
            str(tmp_path),
        ]
    )
    captured = capsys.readouterr()
    assert exit_code == 0
    assert "Findings: 0" in captured.out
    assert (tmp_path / "report.json").exists()
    assert (tmp_path / "report.md").exists()


def test_cli_validation_failure_for_invalid_csv(tmp_path) -> None:  # type: ignore[no-untyped-def]
    exit_code = main(
        [
            "validate",
            "sample_data/customers_invalid.csv",
            "--rules",
            "sample_rules/customer_rules.yaml",
            "--output-dir",
            str(tmp_path),
        ]
    )
    assert exit_code == 1
    report = json.loads((tmp_path / "report.json").read_text(encoding="utf-8"))
    assert report["summary"]["total_findings"] > 0


def test_cli_json_input_and_local_json_rules(tmp_path) -> None:  # type: ignore[no-untyped-def]
    exit_code = main(
        [
            "validate",
            "sample_data/customers_valid.json",
            "--rules",
            "sample_rules/customer_rules.json",
            "--output-dir",
            str(tmp_path),
        ]
    )
    assert exit_code == 0


def test_cli_simulated_mcp_flow(tmp_path) -> None:  # type: ignore[no-untyped-def]
    exit_code = main(
        [
            "validate",
            "sample_data/customers_valid.csv",
            "--rules",
            "mcp://rules/customer-basic",
            "--output-dir",
            str(tmp_path),
        ]
    )
    assert exit_code == 0


def test_cli_mcp_flow_catches_invalid_data(tmp_path) -> None:  # type: ignore[no-untyped-def]
    exit_code = main(
        [
            "validate",
            "sample_data/customers_invalid.csv",
            "--rules",
            "mcp://rules/customer-basic",
            "--output-dir",
            str(tmp_path),
        ]
    )
    assert exit_code == 1
    report = json.loads((tmp_path / "report.json").read_text(encoding="utf-8"))
    assert report["summary"]["total_findings"] > 0
    assert report["summary"]["by_severity"]["error"] > 0


def test_cli_fail_severity_warning_exits_nonzero(tmp_path) -> None:  # type: ignore[no-untyped-def]
    # invalid data has warning-level findings (age_range); lowering threshold should trigger failure
    exit_code = main(
        [
            "validate",
            "sample_data/customers_invalid.csv",
            "--rules",
            "sample_rules/customer_rules.yaml",
            "--output-dir",
            str(tmp_path),
            "--fail-severity",
            "warning",
        ]
    )
    assert exit_code == 1


def test_cli_fail_severity_critical_exits_zero(tmp_path) -> None:  # type: ignore[no-untyped-def]
    # invalid data has no critical findings; raising threshold to critical should pass
    exit_code = main(
        [
            "validate",
            "sample_data/customers_invalid.csv",
            "--rules",
            "sample_rules/customer_rules.yaml",
            "--output-dir",
            str(tmp_path),
            "--fail-severity",
            "critical",
        ]
    )
    assert exit_code == 0


def test_cli_summarize(tmp_path, capsys) -> None:  # type: ignore[no-untyped-def]
    main(
        [
            "validate",
            "sample_data/customers_valid.csv",
            "--rules",
            "sample_rules/customer_rules.yaml",
            "--output-dir",
            str(tmp_path),
        ]
    )
    capsys.readouterr()
    exit_code = main(["summarize", str(tmp_path / "report.json")])
    captured = capsys.readouterr()
    report = json.loads((tmp_path / "report.json").read_text(encoding="utf-8"))
    expected_rows = report["summary"]["total_rows"]
    assert exit_code == 0
    assert f"Rows: {expected_rows}" in captured.out
