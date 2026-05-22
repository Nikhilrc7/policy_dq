# Design

## Architecture

The project uses a CLI-first architecture with a public API layer:

- `cli.py`: parses command arguments and prints output.
- `api.py`: orchestrates parsing, rule loading, validation, reporting, and exit-code decisions.
- `parsers`: converts CSV/JSON input into records.
- `rules`: loads YAML/JSON/MCP rule definitions and normalizes them into `Rule` models.
- `validators/engine.py`: iterates records, dispatches to `rules.py` for per-record rules, then runs uniqueness checks as a second pass across all collected values.
- `validators/rules.py`: stateless functions for required, type, regex, range, and cross-field validation.
- `reporters`: writes JSON and Markdown reports and formats console summaries.
- `mcp`: provides a deterministic simulated MCP resource lookup.

## Validation Flow

1. CLI receives input file, rules source, output directory, and optional severity threshold.
2. API loads records through `parsers.data`.
3. API loads rules through `rules.loader`.
4. Validation engine applies rules in two passes:
   - 4a. Per-record rules (required, type, regex, range, cross_field) are applied row by row.
   - 4b. Uniqueness rules require a full dataset pass; they are evaluated after all records are processed, since a duplicate can only be detected once all values have been seen.
5. Findings are sorted by row, field, and rule id.
6. API computes severity counts and threshold pass/fail.
7. Reporters write `report.json` and `report.md`.
8. CLI prints a console summary and returns the API exit code.

## Report Generation Flow

The JSON reporter serializes dataclasses with stable key ordering. The Markdown reporter renders a concise report with summary metadata, severity counts, and a findings table.

## API Contract

`api.validate()` returns a `ValidationResult` dataclass containing the `ValidationReport`, paths to the written JSON and Markdown files, and an integer exit code (0 = passed, 1 = failed). The CLI uses only the exit code and report paths; it does not re-implement threshold logic.

## MCP Integration Approach

The simulated MCP layer accepts `mcp://rules/<name>` source identifiers and returns rule payloads as if they were retrieved from an MCP resource. This keeps the evaluator-facing workflow real enough to run without external credentials.

## Design Tradeoff

A real remote MCP server would better demonstrate network-based policy retrieval, but it would introduce additional infrastructure setup, external dependencies, and non-deterministic execution during evaluation. 

For this assignment, a locally simulated MCP-backed flow was chosen because it is deterministic, easy to test, portable across environments, and sufficient to demonstrate MCP integration concepts within the assignment scope.
