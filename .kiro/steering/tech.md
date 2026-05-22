# Technical Steering

## Python Version

Use Python 3.11 or newer.

## Package and Tooling

Use `pyproject.toml` with setuptools and a `src` package layout. Use `PyYAML` for YAML parsing.

## Testing

Use pytest. Unit tests should focus on narrow business rules. Integration tests should exercise CLI commands and generated artifacts.

## Typing

Use type hints throughout source files. Prefer dataclasses for simple structured models.

## Formatting and Linting

Use Ruff-compatible style with 100-character line length. Avoid unnecessary dependencies. Run `ruff check src tests` to lint. The line length and target version are configured in `pyproject.toml`.
