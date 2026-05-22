# Codex Usage

Codex was used instead of Kiro because Kiro access was limited by subscription availability.

## Prompts Used

The implementation was driven by the user prompt requesting:

- A Python project named `policy_dq`
- CLI-first implementation with no FastAPI
- `policy-dq validate` and `policy-dq summarize`
- CSV/JSON input support
- YAML/JSON and simulated MCP-backed rule loading
- Required, type, regex, range, uniqueness, and cross-field validators
- JSON, Markdown, and console reports
- Non-zero exit behavior by severity threshold
- Pytest unit and integration tests
- `.kiro/specs`, `.kiro/steering`, and `.kiro/hooks` evidence folders
- Honest `CODEX_USAGE.md` and `KIRO_USAGE.md`

## How Phases Were Implemented

1. Assignment review: extracted the requirements from the provided Word document.
2. Project scaffolding: created `pyproject.toml`, `src/policy_dq`, tests, samples, and documentation folders.
3. Business logic: implemented parsers, rule loading, simulated MCP, validators, reports, and API orchestration.
4. CLI layer: added a thin `argparse` command surface that calls only the API layer.
5. Evidence docs: created Kiro-style specs, steering files, and hook descriptions.
6. Verification: ran pytest and fixed implementation issues found by tests.

## Where AI Helped

Codex helped translate the assignment into a modular implementation plan, write typed Python modules, create deterministic tests, draft documentation, and maintain separation between CLI and business logic.

## What Was Manually Reviewed

The extracted assignment requirements, project structure, rule semantics, CLI behavior, report content, Kiro honesty language, and test outcomes were manually reviewed during implementation.
