# Tasks

## Phase 1 — Project Scaffolding

- [x] Create Python packaging with `src` layout and `pyproject.toml`.
- [x] Define shared typed models: `Rule`, `Finding`, `ValidationSummary`, `ValidationReport`, `ValidationResult`.
- [x] Define `SEVERITY_ORDER` and `Severity` type alias in `models.py`.

## Phase 2 — Parsers

- [x] Implement CSV parser using `csv.DictReader` with UTF-8 encoding.
- [x] Implement JSON parser supporting both array-of-objects and `{"records": [...]}` formats.
- [x] Add `ValueError` for unsupported file extensions.

## Phase 3 — Rule Loading

- [x] Implement YAML rule loading via `PyYAML`.
- [x] Implement JSON rule loading.
- [x] Implement rule schema validation: required `id`, valid `type`, valid `severity`.
- [x] Implement duplicate rule ID detection at load time.
- [x] Implement simulated MCP-backed rule loading via `mcp://rules/<name>` URI scheme.
- [x] Add `ValueError` for unknown MCP sources with helpful message listing known sources.

## Phase 4 — Validation Engine

- [x] Implement `required` validator.
- [x] Implement `type` validator with coercion for string, integer, number, boolean, date.
- [x] Implement `regex` validator using `re.fullmatch`.
- [x] Implement `range` validator with inclusive min/max bounds.
- [x] Implement `cross_field` validator with date/number comparison and operator dispatch.
- [x] Implement `unique` validator as a second-pass dataset-wide check.
- [x] Implement blank value skip logic consistently across all validators.
- [x] Implement finding sort by `(row, field, rule_id)` for deterministic output.

## Phase 5 — Reporting

- [x] Implement JSON reporter with `sort_keys=True` and `default=str` for deterministic output.
- [x] Implement Markdown reporter with findings table and severity summary.
- [x] Implement console summary formatter.
- [x] Verify Markdown pipe character escaping for values containing `|`.

## Phase 6 — API and CLI

- [x] Implement `api.validate()` returning `ValidationResult` with report, file paths, and exit code.
- [x] Implement `api.summarize_report()` for reading existing JSON reports.
- [x] Implement `policy-dq validate` CLI command with `--rules`, `--output-dir`, `--fail-severity`.
- [x] Implement `policy-dq summarize` CLI command.
- [x] Verify CLI delegates all logic to `api.py` — no business logic in command functions.

## Phase 7 — Sample Data and Rules

- [x] Add `sample_data/customers_valid.csv` with 1,000 clean rows.
- [x] Add `sample_data/customers_invalid.csv` with systematic violations of all rule types.
- [x] Add `sample_data/customers_valid.json` for JSON input path testing.
- [x] Add `sample_rules/customer_rules.yaml` covering all 6 validator types.
- [x] Add `sample_rules/customer_rules.json` covering all 6 validator types.
- [x] Add `sample_rules/mcp_customer_basic.txt` documenting the MCP source URI.

## Phase 8 — Testing

- [x] Add unit tests for all 6 validator types (failure paths).
- [x] Add unit tests for validator passing cases (required, range boundary).
- [x] Add unit tests for deterministic finding ordering.
- [x] Add unit tests for severity threshold pass/fail logic.
- [x] Add unit tests for YAML, JSON, and MCP rule loading.
- [x] Add unit tests for duplicate rule ID rejection.
- [x] Add unit test for unknown MCP source error.
- [x] Add unit tests for Markdown report rendering.
- [x] Add unit tests for JSON report and `summarize_report` round-trip.
- [x] Add integration tests for CLI success (valid CSV, exit 0, report files exist).
- [x] Add integration tests for CLI failure (invalid CSV, exit 1, findings in report).
- [x] Add integration tests for JSON input with JSON rules.
- [x] Add integration tests for MCP-backed flow (valid data, exit 0).
- [x] Add integration tests for MCP-backed flow (invalid data, exit 1, error findings).
- [x] Add integration tests for `--fail-severity warning` and `--fail-severity critical`.
- [x] Add integration tests for `summarize` command output.
- [x] Add `conftest.py` with `autouse` fixture to set working directory to project root.

## Phase 9 — Refinements Discovered During Implementation

- [x] Refine `ValidationResult` type: initial API returned only `ValidationReport`; wrapper added to carry file paths and exit code.
- [x] Fix uniqueness finding attribution: initial implementation only reported duplicate row; corrected to report all rows containing the duplicate value.
- [x] Add `--fail-severity` flag: not in initial design; added after recognizing CI vs. manual review threshold needs.
- [x] Normalize blank value handling: established consistent skip-on-blank rule across all validators after discovering inconsistent behavior during testing.
- [x] Fix `customer_rules.json` sample: initial version had only 2 rules; expanded to match YAML coverage for consistent demo behavior.

## Phase 10 — Documentation and Kiro Artifacts

- [x] Write `README.md` with setup, CLI usage, MCP demo commands, test instructions.
- [x] Write `DECISIONS.md` with architecture decisions and tradeoffs.
- [x] Write `KIRO_USAGE.md` documenting spec workflow, steering, hooks, MCP, and corrections.
- [x] Configure `.kiro/hooks/` with 4 executable JSON hook files.
- [x] Review and finalize `.kiro/steering/` files for consistency with implementation.
- [x] Document Kiro usage honestly in KIRO_USAGE.md.
