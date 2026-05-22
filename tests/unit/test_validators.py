from __future__ import annotations

from policy_dq.models import Rule
from policy_dq.validators.engine import validate_records


def test_required_field_validator() -> None:
    findings = validate_records([{"email": ""}], [Rule(id="email_required", type="required", field="email")])
    assert len(findings) == 1
    assert findings[0].field == "email"


def test_required_field_passes_when_present() -> None:
    findings = validate_records(
        [{"email": "a@b.com"}],
        [Rule(id="email_required", type="required", field="email")],
    )
    assert findings == []


def test_type_check_validator() -> None:
    findings = validate_records(
        [{"age": "abc"}],
        [Rule(id="age_integer", type="type", field="age", params={"expected": "integer"})],
    )
    assert findings[0].rule_id == "age_integer"


def test_regex_validator() -> None:
    findings = validate_records(
        [{"email": "bad"}],
        [Rule(id="email_regex", type="regex", field="email", params={"pattern": r"^[^@]+@[^@]+$"})],
    )
    assert len(findings) == 1


def test_range_validator() -> None:
    findings = validate_records(
        [{"age": "17"}],
        [Rule(id="age_range", type="range", field="age", params={"min": 18, "max": 99})],
    )
    assert len(findings) == 1


def test_range_validator_passes_at_boundary() -> None:
    findings = validate_records(
        [{"age": "18"}],
        [Rule(id="age_range", type="range", field="age", params={"min": 18, "max": 99})],
    )
    assert findings == []


def test_uniqueness_validator_reports_both_duplicate_rows() -> None:
    findings = validate_records(
        [{"customer_id": "C001"}, {"customer_id": "C001"}],
        [Rule(id="customer_unique", type="unique", field="customer_id")],
    )
    assert [finding.row for finding in findings] == [1, 2]


def test_cross_field_validator() -> None:
    findings = validate_records(
        [{"start_date": "2024-05-10", "end_date": "2024-05-01"}],
        [
            Rule(
                id="end_after_start",
                type="cross_field",
                field="end_date",
                params={"left_field": "end_date", "operator": ">=", "right_field": "start_date"},
            )
        ],
    )
    assert len(findings) == 1
    assert findings[0].message == "end_date must be >= start_date."


def test_findings_are_deterministically_ordered() -> None:
    findings = validate_records(
        [{"b": "", "a": ""}],
        [
            Rule(id="b_required", type="required", field="b"),
            Rule(id="a_required", type="required", field="a"),
        ],
    )
    assert [finding.rule_id for finding in findings] == ["a_required", "b_required"]
