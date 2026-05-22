"""A deterministic simulated MCP rule source.

This module models an MCP resource lookup without requiring a subscription or a
running external server. Sources use `mcp://rules/<template-name>`.
"""

from __future__ import annotations

import copy
from typing import Any

_RULE_RESOURCES: dict[str, dict[str, Any]] = {
    "mcp://rules/customer-basic": {
        "rules": [
            {
                "id": "customer_id_required",
                "type": "required",
                "field": "customer_id",
                "severity": "error",
            },
            {
                "id": "customer_id_unique",
                "type": "unique",
                "field": "customer_id",
                "severity": "error",
            },
            {
                "id": "email_format",
                "type": "regex",
                "field": "email",
                "pattern": r"^[^@\s]+@[^@\s]+\.[^@\s]+$",
                "severity": "error",
            },
            {
                "id": "age_range",
                "type": "range",
                "field": "age",
                "min": 18,
                "max": 99,
                "severity": "warning",
            },
        ]
    }
}


def list_mcp_sources() -> list[str]:
    return sorted(_RULE_RESOURCES)


def load_mcp_rules(source: str) -> dict[str, Any]:
    try:
        return copy.deepcopy(_RULE_RESOURCES[source])
    except KeyError as exc:
        known = ", ".join(list_mcp_sources())
        raise ValueError(f"Unknown MCP rule source '{source}'. Known sources: {known}") from exc
