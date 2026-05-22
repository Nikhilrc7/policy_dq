# Kiro Usage

This document describes how Kiro was used during the development of `policy_dq`.

## How the Feature Spec Was Used

The project was built using a design-first spec workflow. The technical design (`design.md`) was created first to establish module boundaries, the validation flow, the report generation approach, and the MCP integration strategy. Requirements (`requirements.md`) were then derived from that design and refined to cover functional behavior, non-functional constraints, and acceptance criteria. Tasks (`tasks.md`) were generated last as a concrete implementation checklist tied to the design.

Kiro was used to review the spec documents for gaps — specifically to verify that the design covered all six validator types, that the MCP integration approach was clearly articulated, and that the design tradeoff (simulated vs. real MCP) was documented. Kiro also helped identify missing requirements around `--fail-severity`, error handling contracts, and rule ID uniqueness, which were added to `requirements.md` as targeted improvements.

## Steering Files

Four steering files were created to guide Kiro's behavior throughout the session:

- **`product.md`**: Defines the product purpose, target user (data stewards and analysts), primary use case (CLI-driven validation before data handoff), and success criteria. This kept Kiro focused on practical, runnable output rather than over-engineered abstractions.
- **`tech.md`**: Specifies Python 3.11+, `pyproject.toml` with setuptools, PyYAML, pytest, Ruff, and type hints throughout. This prevented Kiro from suggesting incompatible tooling or unnecessary dependencies.
- **`structure.md`**: Documents the `src` layout, module boundaries (CLI must not contain business logic), naming conventions, and test layout expectations. This was the most actively used steering file — it kept `cli.py` thin and ensured business logic stayed in `api.py`.
- **`quality.md`**: Enforces deterministic output (sorted findings, stable JSON keys), clear `ValueError` messages for bad inputs, and honest documentation about simulated MCP. This directly influenced the sorting logic in `validators/engine.py` and the error messages in `rules/loader.py`.

## Hooks

Four hooks were configured as executable Kiro hook JSON files under `.kiro/hooks/`:

- **`run-tests-after-task.json`**: Runs `pytest` after every spec task completes. This is the primary quality gate — it catches broken validators, report regressions, and CLI failures before a task is marked done.
- **`run-lint-after-task.json`**: Runs `ruff check src tests` after task execution to keep imports, style, and common Python mistakes visible during implementation.
- **`test-coverage-reminder.json`**: Triggers when a new Python source file is created under `src/`. It asks the agent to verify that a corresponding test exists under `tests/unit` or `tests/integration`, preventing business logic from being added without coverage.
- **`block-dangerous-shell.json`**: Intercepts shell tool calls before execution and asks the agent to review commands containing destructive patterns (`rm -rf`, `git reset --hard`, etc.) before proceeding.

The `run-tests-after-task` hook provided the most value — it surfaced a cross-field validator edge case during implementation that would otherwise have been missed until manual testing.

## MCP Integration

MCP integration is implemented in `src/policy_dq/mcp/simulated.py`. The module exposes a `load_mcp_rules(source)` function that accepts `mcp://rules/<name>` URIs and returns rule payloads as if they were retrieved from a live MCP resource server.

The simulated source `mcp://rules/customer-basic` provides four rules covering required fields, uniqueness, email format, and age range. It is invoked through the same `load_rules()` path as local YAML/JSON files, so the MCP flow exercises the full validation pipeline.

A real remote MCP server was considered but not implemented. The tradeoff is documented in `design.md`: a local simulation is deterministic, portable, and testable without external credentials, which is appropriate for an assignment that must be evaluated in any environment.

To run the MCP-backed flow:

```bash
policy-dq validate sample_data/customers_valid.csv --rules mcp://rules/customer-basic --output-dir reports/mcp
```

## Where Kiro Accelerated Development

- Spec review workflow: After importing the initial codebase into Kiro, the spec review was run interactively — Kiro read the existing requirements.md and design.md, cross-referenced them against the source code, and identified specific gaps. The `--fail-severity` flag, error handling contract, and rule ID uniqueness requirement were all missing from the initial draft and were added based on Kiro's targeted suggestions. The tasks.md was then updated to reflect the expanded requirements.
- Spec gap analysis: Kiro identified missing requirements (error handling contract, severity ordering, rule ID uniqueness) that were not in the initial draft.
- Steering file content: Kiro helped draft the initial content for all four steering files based on the project structure and tooling choices.
- Hook configuration: Kiro converted the hook intent descriptions into valid JSON hook files with correct schema and event types.
- Design review: Kiro flagged that the `validators/engine.py` vs `validators/rules.py` split was not explained in the design, and that the `ValidationResult` API contract was missing from the design document.

## Where Kiro Output Was Overridden or Corrected

- The initial spec draft used a requirements-first structure. This was corrected to reflect the actual design-first workflow used during implementation.
- Kiro initially suggested adding a `conftest.py` with shared fixtures. This was declined — the test suite is small enough that local fixtures are clearer.
- The README originally contained an inaccurate statement about Kiro not being used. This was corrected to accurately reflect that Kiro was used for spec review, steering, and hook configuration after the initial implementation was imported into the workspace.
