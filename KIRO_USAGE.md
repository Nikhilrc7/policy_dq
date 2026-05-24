# Kiro Usage

This document describes how Kiro was used during the development of `policy_dq`.

## How the Feature Spec Was Used

The project was built using a design-first spec workflow. The technical design (`design.md`) was drafted first to establish module boundaries, the validation flow, the report generation approach, and the MCP integration strategy. Requirements (`requirements.md`) were then derived from that design and refined to cover functional behavior, non-functional constraints, and acceptance criteria. Tasks (`tasks.md`) were generated last as a concrete implementation checklist tied to the design.

Kiro was used to review the spec documents for gaps after the initial drafts were written. Specifically, Kiro cross-referenced the design against the source code and identified several items that were missing from the initial draft:

- The `--fail-severity` flag was absent from requirements entirely. It was added after Kiro flagged that the exit code behavior had no configurable threshold documented.
- The error handling contract (what `ValueError` messages should be raised and when) was not specified. Kiro identified this as a gap that would make the implementation non-deterministic across contributors.
- Rule ID uniqueness enforcement was not mentioned in requirements. Kiro flagged that duplicate IDs would cause silent ambiguity in reports.
- The `ValidationResult` wrapper type was missing from the design's API contract section. The initial design only described `ValidationReport`.

After each gap was identified, the spec was updated before the corresponding code was written or revised. This iterative loop — draft spec, review with Kiro, update spec, implement — was the core workflow.

## Steering Files

Four steering files were created before implementation began. Each was written to constrain Kiro's suggestions to the project's actual requirements.

- **`product.md`**: Written first to anchor the product purpose and target user. Without this, Kiro's initial suggestions leaned toward a web API rather than a CLI tool. The steering file explicitly states "primary use case: run a local CLI command" which kept suggestions grounded.
- **`tech.md`**: Written to prevent tooling drift. Kiro initially suggested `click` for the CLI layer. The steering file specifying `argparse` (standard library only) redirected this. It also locked in `PyYAML`, `pytest`, and `ruff` to avoid dependency sprawl.
- **`structure.md`**: The most actively referenced steering file during implementation. The rule "CLI must not perform validation, reporting, or parsing directly" was enforced by this file. When Kiro generated an early draft of `cli.py` that included inline validation logic, the structure steering was used to redirect it to delegate to `api.py`.
- **`quality.md`**: Written after the first validator implementation produced non-deterministic finding order in tests. The steering rule "sort findings by row, field, and rule id" was added to `quality.md` and then used to guide the engine implementation. The `sort_keys=True` JSON requirement came from the same session.

## Hooks

The hooks were configured incrementally as specific problems were encountered during implementation.

- **`run-tests-after-task.json`**: Added after the cross-field validator was implemented and a subtle date comparison edge case was missed until the next manual test run. The hook ensures `pytest` runs automatically after every task, catching regressions immediately rather than at the end of a session.
- **`run-lint-after-task.json`**: Added after a task introduced an unused import that wasn't caught until a manual `ruff check` run. The hook runs `ruff check src tests` after every task to keep the codebase clean continuously.
- **`test-coverage-reminder.json`**: Added after the `mcp/simulated.py` module was created without a corresponding unit test. The hook triggers on `fileCreated` for `src/**/*.py` and asks the agent to verify test coverage exists for the new module.
- **`block-dangerous-shell.json`**: Added as a precaution after a task involved cleaning up generated report files. The hook intercepts shell commands containing destructive patterns (`rm -rf`, `git reset --hard`) and requires explicit confirmation before proceeding.

## MCP Integration

The MCP integration decision went through two iterations.

The initial design assumed a real MCP server could be used. After researching the setup requirements — a running server process, authentication, network availability during evaluation — it became clear this would make the project non-portable. An evaluator running the project in a different environment would not be able to reproduce the MCP flow.

The decision was made to simulate MCP locally using a `mcp://rules/<name>` URI scheme that routes through the same `load_rules()` path as local files. The simulation uses `copy.deepcopy()` to ensure each call returns an independent payload, matching the behavior of a real network resource that returns a fresh response per request.

The key design constraint was that the MCP module must be replaceable. The rest of the system — `rules/loader.py`, `validators/engine.py`, `api.py` — does not know whether rules came from a file or MCP. This means a real MCP client could be dropped into `mcp/simulated.py` without changing any other module.

What a production MCP integration would add: a real server process, resource versioning, authentication, caching, and network error handling. These were deferred as out of scope for an assignment that must run portably.

To run the MCP-backed flow:

```bash
# Valid data — expects 0 findings
policy-dq validate sample_data/customers_valid.csv --rules mcp://rules/customer-basic --output-dir reports/mcp

# Invalid data — shows MCP-backed validation catching real errors
policy-dq validate sample_data/customers_invalid.csv --rules mcp://rules/customer-basic --output-dir reports/mcp_check
```

## Where Kiro Accelerated Development

- **Initial spec structure**: Kiro generated the first draft of `requirements.md` and `design.md` from a description of the project. The drafts were usable starting points that covered the main functional requirements but missed several constraints (blank value handling, CSV string coercion, `--fail-severity`).
- **Steering file drafting**: Kiro drafted the initial content for all four steering files. The drafts were accurate but generic. Each was refined to add project-specific rules — for example, the `quality.md` determinism rule and the `structure.md` CLI boundary rule were added manually after the initial draft.
- **Hook JSON conversion**: The hook intent was described in plain text first. Kiro converted the descriptions into valid Kiro hook JSON files with correct schema, event types, and command strings. The `preToolUse` hook for shell blocking required two iterations — the first draft used an incorrect `toolTypes` value.
- **Test gap identification**: Kiro identified that the initial test suite had no test for the MCP flow against invalid data, no test for the unknown MCP source error, and no test for the range validator boundary value. These were added based on Kiro's suggestions.
- **Design review**: Kiro flagged that the `validators/engine.py` vs `validators/rules.py` split was not explained in the design, and that the `ValidationResult` API contract was missing. Both were added to `design.md`.

## Where Kiro Output Was Overridden or Corrected

- **Initial CLI draft included business logic**: Kiro's first `cli.py` draft computed the exit code from the report summary directly in the command function. This was corrected to move threshold logic into `api.py` and have the CLI return `result.exit_code` directly.
- **Suggested `conftest.py` with shared fixtures**: Kiro suggested a `conftest.py` with reusable fixtures for `ValidationReport` and `Rule` objects. This was declined — the test suite is small enough that inline construction is clearer. A `conftest.py` was later added, but only for the working directory fixture, not for shared data fixtures.
- **Suggested abstract `Reporter` base class**: Kiro suggested an abstract base class for reporters to enforce a common interface. This was rejected — the three reporters have different signatures and forcing a common interface would add indirection without benefit at this scale.
- **Suggested `click` for CLI**: Kiro's initial tooling suggestion included `click`. This was overridden by the `tech.md` steering file specifying `argparse` (standard library only).
- **Hook schema errors**: The first draft of `block-dangerous-shell.json` used `"toolTypes": "shell"` (a string) instead of `"toolTypes": ["shell"]` (an array). This was corrected after the hook failed to load in Kiro.
- **Spec tone**: The initial spec drafts read like final documentation rather than engineering plans. Sections describing alternatives considered, constraints discovered during implementation, and deferred scope were added manually to make the spec reflect the actual development process.
