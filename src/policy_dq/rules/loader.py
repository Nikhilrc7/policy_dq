"""Local and MCP-backed rule loading."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import yaml

from policy_dq.mcp.simulated import load_mcp_rules
from policy_dq.models import Rule

VALID_RULE_TYPES: set[str] = {"required", "type", "regex", "range", "unique", "cross_field"}
VALID_SEVERITIES: set[str] = {"info", "warning", "error", "critical"}


def load_rules(source: str) -> list[Rule]:
    if source.startswith("mcp://"):
        payload = load_mcp_rules(source)
    else:
        payload = _load_local_rules(Path(source))
    return parse_rules(payload)


def parse_rules(payload: Any) -> list[Rule]:
    raw_rules = payload.get("rules") if isinstance(payload, dict) else payload
    if not isinstance(raw_rules, list):
        raise ValueError("Rules payload must be a list or an object containing a 'rules' list.")
    rules = [_parse_rule(item) for item in raw_rules]
    ids = [rule.id for rule in rules]
    if len(ids) != len(set(ids)):
        raise ValueError("Rule ids must be unique.")
    return rules


def _load_local_rules(path: Path) -> Any:
    if not path.exists():
        raise FileNotFoundError(f"Rules file not found: {path}")
    with path.open("r", encoding="utf-8") as handle:
        if path.suffix.lower() in {".yaml", ".yml"}:
            return yaml.safe_load(handle)
        if path.suffix.lower() == ".json":
            return json.load(handle)
    raise ValueError("Rules must be YAML (.yaml/.yml), JSON (.json), or mcp:// source.")


def _parse_rule(raw: Any) -> Rule:
    if not isinstance(raw, dict):
        raise ValueError("Each rule must be an object.")
    rule_id = str(raw.get("id") or "").strip()
    rule_type = str(raw.get("type") or "").strip()
    severity = str(raw.get("severity") or "error").strip()
    if not rule_id:
        raise ValueError("Each rule must include a non-empty id.")
    if rule_type not in VALID_RULE_TYPES:
        raise ValueError(f"Unsupported rule type for {rule_id}: {rule_type}")
    if severity not in VALID_SEVERITIES:
        raise ValueError(f"Unsupported severity for {rule_id}: {severity}")
    params = {key: value for key, value in raw.items() if key not in _KNOWN_RULE_KEYS}
    return Rule(
        id=rule_id,
        type=rule_type,  # type: ignore[arg-type]
        field=raw.get("field"),
        severity=severity,  # type: ignore[arg-type]
        message=raw.get("message"),
        params=params,
    )


_KNOWN_RULE_KEYS = {"id", "type", "field", "severity", "message"}
