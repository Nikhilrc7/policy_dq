# Structure Steering

## Folder Structure

- `src/policy_dq/api.py`: public orchestration API.
- `src/policy_dq/cli.py`: command parsing only.
- `src/policy_dq/models.py`: shared dataclasses and severity ordering.
- `src/policy_dq/parsers`: input data loading.
- `src/policy_dq/rules`: rule loading and normalization.
- `src/policy_dq/validators/engine.py`: orchestrates record iteration and uniqueness checks.
- `src/policy_dq/validators/rules.py`: stateless per-rule validator functions.
- `src/policy_dq/reporters`: report formatting and writing.
- `src/policy_dq/mcp`: simulated MCP resources.
- `tests/unit`: focused module tests.
- `tests/integration`: CLI and end-to-end flow tests.

## Module Boundaries

The CLI must not perform validation, reporting, or parsing directly. Business logic must be callable through `api.py`.

## Naming Rules

Use plain, descriptive module and function names. Rule ids in samples should be stable and snake_case.

## Test Layout

Mirror the functional areas in test filenames and keep fixtures local unless they are reused broadly.
