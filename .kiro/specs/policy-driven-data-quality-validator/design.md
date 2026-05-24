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

## Alternatives Considered

**Embedding validators inside the Rule model:** An early sketch had each `Rule` carry a `validate(record)` method. This was rejected because it would couple the data model to validation logic, making the model harder to serialize and the validators harder to test in isolation. Keeping validators as stateless functions in `rules.py` means they can be tested with plain dicts and `Rule` instances without any framework setup.

**Single-pass validation for all rule types:** The initial design assumed all validators could run row by row. This broke down when implementing uniqueness — a duplicate can only be detected after all rows have been seen. Rather than making uniqueness stateful within the per-record loop, the engine was split into two passes. This keeps per-record validators stateless and makes the uniqueness logic explicit and isolated.

**Plugin-style validator registry:** A registry pattern (mapping rule type strings to validator classes) was considered for extensibility. It was deferred because the current six rule types fit cleanly in a dispatch function, and a registry would add indirection without benefit at this scale. The dispatch function in `validate_record_rule()` is the extension point — adding a new rule type requires one new `if` branch and one new function.

**Separate reporter interface/base class:** An abstract `Reporter` base class was considered. Rejected — the three reporters (JSON, Markdown, console) have different signatures and different output targets. Forcing them into a common interface would require awkward parameter handling. They are better as independent functions called explicitly from `api.py`.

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

The JSON reporter serializes dataclasses with stable key ordering (`sort_keys=True`). The Markdown reporter renders a concise report with summary metadata, severity counts, and a findings table. Both reporters receive a fully-formed `ValidationReport` dataclass — they do not query the filesystem or re-run validation.

Determinism was a deliberate constraint from the start. Reports must be byte-for-byte identical across runs with the same input. This required:
- Sorting findings by `(row, field, rule_id)` before writing
- Using `sort_keys=True` in JSON serialization
- Iterating severity levels in a fixed order in Markdown

## API Contract

`api.validate()` returns a `ValidationResult` dataclass containing the `ValidationReport`, paths to the written JSON and Markdown files, and an integer exit code (0 = passed, 1 = failed). The CLI uses only the exit code and report paths; it does not re-implement threshold logic.

This boundary was important to establish early. An initial draft had the CLI computing the exit code from the report summary. That was moved to `api.py` so the threshold logic is testable without invoking the CLI.

## MCP Integration Approach

The simulated MCP layer accepts `mcp://rules/<name>` source identifiers and returns rule payloads as if they were retrieved from an MCP resource. This keeps the evaluator-facing workflow real enough to run without external credentials.

The MCP module is isolated behind the `rules/loader.py` interface — the rest of the system does not know whether rules came from a file or MCP. This means the MCP simulation can be replaced with a real MCP client without changing any other module.

**What a production MCP integration would include:**
- An actual MCP server process exposing rule resources via the MCP protocol
- Authentication and resource versioning
- Caching to avoid repeated network calls during validation
- Error handling for network failures and resource-not-found responses

These were intentionally deferred. The simulation demonstrates the integration pattern without the infrastructure overhead.

## Design Tradeoff

A real remote MCP server would better demonstrate network-based policy retrieval, but it would introduce additional infrastructure setup, external dependencies, and non-deterministic execution during evaluation.

For this assignment, a locally simulated MCP-backed flow was chosen because it is deterministic, easy to test, portable across environments, and sufficient to demonstrate MCP integration concepts within the assignment scope.

## Design Adjustments During Implementation

**Parser normalization:** The initial design assumed parsers would return typed records. During implementation it became clear that CSV always returns strings and JSON may return mixed types. Rather than adding type coercion to parsers, the decision was made to keep parsers as thin record loaders and push all type handling into validators. This is documented in requirements as an assumption.

**`--fail-severity` flag:** Not in the initial design. Added after recognizing that the exit code behavior needed to be configurable for different environments. The flag was wired through `api.validate()` rather than computed in the CLI to keep the threshold logic testable.

**`ValidationResult` wrapper:** The initial API returned only `ValidationReport`. During implementation it became clear that the CLI also needed the output file paths and exit code. Rather than returning a tuple, a `ValidationResult` dataclass was introduced to keep the return type explicit and typed.

**Blank value handling:** The initial validator design did not specify behavior for blank/None values. During implementation, a consistent rule was established: blank values skip all validators except `required`. This was added to requirements as a constraint after it was discovered during testing.

**Uniqueness finding row attribution:** The first implementation of uniqueness validation only reported the duplicate row, not the original. This was corrected to report all rows containing the duplicate value, which is more useful for data stewards who need to find and fix both occurrences.
