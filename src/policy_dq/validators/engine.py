"""Validation orchestration."""

from __future__ import annotations

from collections import defaultdict
from typing import Any

from policy_dq.models import Finding, Rule
from policy_dq.validators.rules import validate_record_rule


def validate_records(records: list[dict[str, Any]], rules: list[Rule]) -> list[Finding]:
    findings: list[Finding] = []
    for row_number, record in enumerate(records, start=1):
        for rule in rules:
            if rule.type != "unique":
                findings.extend(validate_record_rule(record, row_number, rule))
    findings.extend(_validate_uniqueness(records, rules))
    return sorted(findings, key=lambda item: item.sort_key())


def _validate_uniqueness(records: list[dict[str, Any]], rules: list[Rule]) -> list[Finding]:
    findings: list[Finding] = []
    for rule in rules:
        if rule.type != "unique":
            continue
        field = _require_field(rule)
        seen: dict[Any, int] = {}
        duplicates: dict[Any, list[int]] = defaultdict(list)
        for row_number, record in enumerate(records, start=1):
            value = record.get(field)
            if _is_blank(value):
                continue
            if value in seen:
                duplicates[value].append(row_number)
                if len(duplicates[value]) == 1:
                    duplicates[value].insert(0, seen[value])
            else:
                seen[value] = row_number
        for value, rows in sorted(duplicates.items(), key=lambda item: str(item[0])):
            for row_number in rows:
                findings.append(
                    Finding(
                        rule_id=rule.id,
                        severity=rule.severity,
                        row=row_number,
                        field=field,
                        message=rule.message or f"{field} must be unique.",
                        value=value,
                    )
                )
    return findings


def _require_field(rule: Rule) -> str:
    if not rule.field:
        raise ValueError(f"Rule {rule.id} requires a field.")
    return rule.field


def _is_blank(value: Any) -> bool:
    return value is None or (isinstance(value, str) and value.strip() == "")
