# Architecture Decisions

## CLI-First, API-Centered

The CLI is implemented with standard-library `argparse` and delegates entirely to `policy_dq.api`. This keeps command parsing separate from validation behavior and makes the business logic testable without invoking the CLI.

An early draft of `cli.py` computed the exit code from the report summary directly in the command function. This was moved to `api.py` after recognizing that threshold logic needed to be testable in isolation — the integration tests call `api.validate()` directly, not through the CLI.

## Rule Schema

Rules are normalized into a typed `Rule` dataclass at load time. Rule-specific configuration (pattern, min, max, operator, etc.) remains in a `params` dict so new validators can be added without changing the public model for every option.

The alternative — a separate dataclass per rule type — was considered and rejected. It would require a union type or base class for the rule list, adding complexity without benefit for the current six rule types.

## Simulated MCP

A real remote MCP server was considered but not implemented. The constraint was portability: an evaluator running the project in a different environment must be able to reproduce the MCP flow without credentials or a running server.

The simulation uses a `mcp://rules/<name>` URI scheme that routes through the same `load_rules()` path as local files. The MCP module is isolated — the rest of the system does not know whether rules came from a file or MCP. This means a real MCP client can replace `mcp/simulated.py` without changing any other module.

## Deterministic Reports

Findings are sorted by `(row, field, rule_id)`. JSON output uses `sort_keys=True`. Severity levels are iterated in a fixed order in Markdown.

This was not an afterthought — it was established as a requirement after the first test run produced non-deterministic finding order when two rules fired on the same row. The sort key was added to `Finding.sort_key()` and the engine was updated to sort before returning.

## Severity Threshold

The API computes exit behavior from a severity ordering: `info < warning < error < critical`. The CLI returns non-zero when any finding is at or above the requested threshold.

The `--fail-severity` flag was not in the initial design. It was added after recognizing that CI pipelines and manual review sessions need different thresholds — CI might fail on `warning`, while a manual review session might only care about `error` and above. The default of `error` preserves the most common expectation.

## Two-Pass Validation

Per-record rules (required, type, regex, range, cross_field) are applied row by row. Uniqueness rules are evaluated in a second pass after all records are processed, because a duplicate can only be detected once all values have been seen.

The alternative — making uniqueness stateful within the per-record loop — was rejected because it would require the per-record validators to carry state between rows, breaking their stateless design. The two-pass approach keeps per-record validators pure functions and isolates the stateful uniqueness logic in `_validate_uniqueness()`.

A secondary fix was needed during implementation: the first uniqueness implementation only reported the duplicate row, not the original. This was corrected to report all rows containing the duplicate value, which is more useful for data stewards who need to locate and fix both occurrences.

## Parser Design

Parsers are thin record loaders. They return `list[dict[str, Any]]` and do no type coercion. All type handling is pushed into validators.

This was a deliberate choice after recognizing that CSV always returns strings and JSON may return mixed types. Coercing in the parser would require the parser to know about rule types, creating a dependency that doesn't belong there. Validators coerce values as needed using `_coerce_type()` and `_to_float()` / `_to_date()` helpers.

## Deferred Scope

- No FastAPI or web server — the assignment is CLI-first and a web layer adds no value here.
- No remote MCP server process — portability constraint, documented above.
- No plugin-style validator registry — the dispatch function in `validate_record_rule()` is sufficient for six rule types. A registry would add indirection without benefit at this scale.
- No streaming validation — all records are loaded into memory. Acceptable for the dataset sizes in this assignment.
- No output filtering by severity — all findings are included in reports regardless of threshold. The threshold only affects exit code.
