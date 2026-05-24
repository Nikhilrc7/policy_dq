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

## Assumptions and Constraints Discovered During Design

- CSV values are always strings after parsing. Validators must coerce values to the expected type rather than assuming the input is already typed. This was identified when designing the type and range validators — a CSV `age` field arrives as `"25"`, not `25`.
- Blank values (empty string or None) should be skipped by most validators. A blank field should only trigger a finding if the rule type is `required`. This avoids false positives when optional fields are absent.
- Rule files may use either `expected` or `expected_type` as the param key for type validators, depending on the author's convention. The implementation must handle both to avoid brittle rule files.
- The `--fail-severity` flag was not in the initial design draft. It was added after recognizing that different environments (CI vs. manual review) need different thresholds. The default of `error` preserves backward-compatible behavior.
- Rule ID uniqueness must be enforced at load time, not at validation time. Duplicate IDs would cause silent result ambiguity in reports.
- MCP integration must work without external credentials or a running server. This constraint drove the decision to simulate MCP locally rather than implement a real server.

## Deferred Requirements

- Streaming validation for very large files (>1M rows) — current implementation loads all records into memory.
- Rule inheritance or rule set composition — rules are currently flat lists with no grouping.
- Per-field severity overrides — severity is currently set at the rule level, not per-field.
- Output filtering by severity — reports currently include all findings regardless of threshold.
