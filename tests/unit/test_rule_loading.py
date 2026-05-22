from __future__ import annotations

import pytest

from policy_dq.rules.loader import load_rules, parse_rules


def test_load_yaml_rules() -> None:
    rules = load_rules("sample_rules/customer_rules.yaml")
    assert [rule.id for rule in rules][:2] == ["customer_id_required", "customer_id_unique"]
    assert rules[-1].type == "cross_field"


def test_load_json_rules() -> None:
    rules = load_rules("sample_rules/customer_rules.json")
    assert len(rules) == 8
    rule_ids = {rule.id for rule in rules}
    assert "customer_id_required" in rule_ids
    assert "email_format" in rule_ids
    assert "end_after_start" in rule_ids
    email_rule = next(r for r in rules if r.id == "email_format")
    assert email_rule.params["pattern"].startswith("^[^@")


def test_load_mcp_rules() -> None:
    rules = load_rules("mcp://rules/customer-basic")
    assert {rule.id for rule in rules} >= {"customer_id_required", "email_format"}


def test_duplicate_rule_ids_are_rejected() -> None:
    with pytest.raises(ValueError, match="unique"):
        parse_rules(
            {
                "rules": [
                    {"id": "same", "type": "required", "field": "a"},
                    {"id": "same", "type": "required", "field": "b"},
                ]
            }
        )


def test_unknown_mcp_source_raises() -> None:
    with pytest.raises(ValueError, match="Unknown MCP rule source"):
        load_rules("mcp://rules/nonexistent")
