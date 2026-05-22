"""Individual validator functions."""

from __future__ import annotations

import operator
import re
from datetime import date, datetime
from typing import Any, Callable

from policy_dq.models import Finding, Rule


def validate_record_rule(record: dict[str, Any], row_number: int, rule: Rule) -> list[Finding]:
    if rule.type == "required":
        return _validate_required(record, row_number, rule)
    if rule.type == "type":
        return _validate_type(record, row_number, rule)
    if rule.type == "regex":
        return _validate_regex(record, row_number, rule)
    if rule.type == "range":
        return _validate_range(record, row_number, rule)
    if rule.type == "cross_field":
        return _validate_cross_field(record, row_number, rule)
    return []


def _validate_required(record: dict[str, Any], row_number: int, rule: Rule) -> list[Finding]:
    field = _field(rule)
    value = record.get(field)
    if value is None or (isinstance(value, str) and value.strip() == ""):
        return [_finding(rule, row_number, field, rule.message or f"{field} is required.", value)]
    return []


def _validate_type(record: dict[str, Any], row_number: int, rule: Rule) -> list[Finding]:
    field = _field(rule)
    value = record.get(field)
    expected = str(rule.params.get("expected") or rule.params.get("expected_type") or "")
    if _is_blank(value) or _coerce_type(value, expected) is not None:
        return []
    return [_finding(rule, row_number, field, rule.message or f"{field} must be {expected}.", value)]


def _validate_regex(record: dict[str, Any], row_number: int, rule: Rule) -> list[Finding]:
    field = _field(rule)
    value = record.get(field)
    pattern = str(rule.params.get("pattern") or "")
    if _is_blank(value) or re.fullmatch(pattern, str(value)):
        return []
    return [_finding(rule, row_number, field, rule.message or f"{field} does not match pattern.", value)]


def _validate_range(record: dict[str, Any], row_number: int, rule: Rule) -> list[Finding]:
    field = _field(rule)
    value = record.get(field)
    if _is_blank(value):
        return []
    number = _to_float(value)
    min_value = rule.params.get("min")
    max_value = rule.params.get("max")
    out_of_range = (
        number is None
        or (min_value is not None and number < float(min_value))
        or (max_value is not None and number > float(max_value))
    )
    if out_of_range:
        return [
            _finding(
                rule,
                row_number,
                field,
                rule.message or f"{field} must be between {min_value} and {max_value}.",
                value,
            )
        ]
    return []


def _validate_cross_field(record: dict[str, Any], row_number: int, rule: Rule) -> list[Finding]:
    left = str(rule.params.get("left_field") or rule.field or "")
    right = str(rule.params.get("right_field") or "")
    op_name = str(rule.params.get("operator") or ">=")
    if not left or not right:
        raise ValueError(f"Cross-field rule {rule.id} requires left_field and right_field.")
    left_value = record.get(left)
    right_value = record.get(right)
    if _is_blank(left_value) or _is_blank(right_value):
        return []
    comparable_left = _to_comparable(left_value)
    comparable_right = _to_comparable(right_value)
    compare = _OPERATORS.get(op_name)
    if compare is None:
        raise ValueError(f"Unsupported cross-field operator for {rule.id}: {op_name}")
    try:
        passed = compare(comparable_left, comparable_right)
    except TypeError:
        passed = False
    if passed:
        return []
    message = rule.message or f"{left} must be {op_name} {right}."
    return [_finding(rule, row_number, left, message, left_value)]


def _field(rule: Rule) -> str:
    if not rule.field:
        raise ValueError(f"Rule {rule.id} requires a field.")
    return rule.field


def _finding(rule: Rule, row_number: int, field: str, message: str, value: Any) -> Finding:
    return Finding(rule_id=rule.id, severity=rule.severity, row=row_number, field=field, message=message, value=value)


def _is_blank(value: Any) -> bool:
    return value is None or (isinstance(value, str) and value.strip() == "")


def _coerce_type(value: Any, expected: str) -> Any | None:
    if expected == "string":
        return value if isinstance(value, str) else None
    if expected == "integer":
        try:
            if isinstance(value, bool):
                return None
            text = str(value)
            return int(text) if re.fullmatch(r"[-+]?\d+", text) else None
        except (TypeError, ValueError):
            return None
    if expected == "number":
        return _to_float(value)
    if expected == "boolean":
        if isinstance(value, bool):
            return value
        if isinstance(value, str) and value.lower() in {"true", "false"}:
            return value.lower() == "true"
    if expected == "date":
        return _to_date(value)
    return None


def _to_float(value: Any) -> float | None:
    try:
        if isinstance(value, bool):
            return None
        return float(value)
    except (TypeError, ValueError):
        return None


def _to_date(value: Any) -> date | None:
    if isinstance(value, date) and not isinstance(value, datetime):
        return value
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, str):
        try:
            return date.fromisoformat(value)
        except ValueError:
            return None
    return None


def _to_comparable(value: Any) -> Any:
    parsed_date = _to_date(value)
    if parsed_date is not None:
        return parsed_date
    parsed_number = _to_float(value)
    return parsed_number if parsed_number is not None else value


_OPERATORS: dict[str, Callable[[Any, Any], bool]] = {
    "==": operator.eq,
    "!=": operator.ne,
    ">": operator.gt,
    ">=": operator.ge,
    "<": operator.lt,
    "<=": operator.le,
}
