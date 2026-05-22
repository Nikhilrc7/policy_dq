# Requirements

## User Story

As a data steward or policy analyst, I want to validate structured CSV and JSON datasets against configurable policies so that data quality issues are detected consistently before downstream use.

## Functional Requirements

- Support CLI command `policy-dq validate <input-file> --rules <rules-file-or-mcp-source> --output-dir <path>`.
- Support CLI command `policy-dq summarize <report.json>`.
- Load CSV and JSON datasets.
- Load validation rules from local YAML and JSON files.
- Load validation rules from a simulated MCP-backed source.
- Implement validators for required field, type check, regex, min/max range, uniqueness, and cross-field comparison.
- Generate console summary, `report.json`, and `report.md`.
- Accept an optional `--fail-severity` flag (default: `error`) that sets the minimum severity level at which validation is considered failed.
- Return a non-zero exit code when findings meet or exceed the configured severity threshold.
- The `summarize` command reads a `report.json` file and prints a single-line summary of rows, rules, findings, per-severity counts, and threshold pass/fail status.
- Keep CLI functions thin and route business behavior through `src/policy_dq/api.py`.
- Raise clear `ValueError` messages for: unsupported input formats, malformed rule definitions, unsupported rule types or operators, duplicate rule IDs, and unknown MCP sources.

## Non-Functional Requirements

- Python 3.11+.
- Type hints throughout source code.
- Deterministic finding ordering and report output.
- Clear module boundaries for parsers, rules, validators, reporters, API, MCP, and CLI.
- Pytest unit and integration tests.
- Severity levels follow a fixed ordering: `info < warning < error < critical`. Threshold comparison must use this ordering.
- Rule IDs within a single rules file must be unique; duplicate IDs must be rejected at load time.

## Acceptance Criteria

- Valid sample data exits with status `0`.
- Invalid sample data exits non-zero at the default `error` threshold.
- JSON and Markdown reports are generated for every validation run.
- Local rule loading and simulated MCP rule loading are covered by tests.
