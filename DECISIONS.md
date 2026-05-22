# Architecture Decisions

## CLI-First, API-Centered

The CLI is implemented with standard-library `argparse` and delegates to `policy_dq.api`. This keeps command parsing separate from validation behavior and makes the business logic easy to test.

## Rule Schema

Rules are normalized into a typed `Rule` dataclass. Rule-specific configuration remains in `params` so new validators can be added without changing the public model for every option.

## Simulated MCP

A real remote MCP server was considered but not implemented. A deterministic `mcp://rules/customer-basic` source is implemented as a local simulated MCP resource instead. This preserves the retrieval flow and testability without requiring external services or credentials. The tradeoff is documented in `design.md`.

## Deterministic Reports

Findings are sorted by row, field, and rule id. JSON output uses sorted keys. This makes tests stable and reports easier to compare.

## Severity Threshold

The API computes exit behavior from a severity ordering: `info < warning < error < critical`. The CLI returns non-zero when any finding is at or above the requested threshold.

## Two-Pass Validation

Per-record rules (required, type, regex, range, cross_field) are applied row by row. Uniqueness rules are evaluated in a second pass after all records are processed, because a duplicate can only be detected once all values have been seen. This keeps the per-record validators stateless and the uniqueness logic isolated in `validators/engine.py`.

## Deferred Scope

- No FastAPI or web server, per user instruction.
- No remote MCP server process.
- No plugin-style validator registry beyond the current modular validator functions.
- No automatic lint command in the test run, although `.kiro/hooks` documents the intended automation.
