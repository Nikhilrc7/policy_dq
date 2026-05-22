# policy_dq

`policy_dq` is a CLI-first Python 3.11+ project for validating CSV and JSON datasets against policy-driven data quality rules. It generates console, JSON, and Markdown reports and exits non-zero when findings meet or exceed a configured severity threshold.

Kiro was used for spec-driven development, steering file authoring, hook configuration, and implementation review. The initial codebase was imported into Kiro, which was then used to refine the feature spec, identify requirement gaps, and configure the hooks. See `KIRO_USAGE.md` for a full account of how Kiro was used.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -e ".[dev]"
```

## CLI

```bash
policy-dq validate sample_data/customers_valid.csv --rules sample_rules/customer_rules.yaml --output-dir reports/valid
policy-dq validate sample_data/customers_invalid.csv --rules sample_rules/customer_rules.yaml --output-dir reports/invalid
policy-dq summarize reports/invalid/report.json
```

The failure threshold defaults to `error`:

```bash
policy-dq validate sample_data/customers_invalid.csv --rules sample_rules/customer_rules.yaml --output-dir reports/strict --fail-severity warning
```

## MCP-Backed Rule Loading

This project includes a deterministic simulated MCP rule source so the flow can be evaluated without a paid Kiro subscription or external MCP server.

```bash
# Valid data — expects 0 findings
policy-dq validate sample_data/customers_valid.csv --rules mcp://rules/customer-basic --output-dir reports/mcp

# Invalid data — shows MCP-backed validation catching real errors
policy-dq validate sample_data/customers_invalid.csv --rules mcp://rules/customer-basic --output-dir reports/mcp_check
```

Supported simulated source:

- `mcp://rules/customer-basic` — provides 4 rules: `customer_id_required`, `customer_id_unique`, `email_format`, `age_range`

Implementation lives in `src/policy_dq/mcp/simulated.py`.

## Rule Types

- `required`: field must be present and non-blank
- `type`: supports `string`, `integer`, `number`, `boolean`, and ISO `date`
- `regex`: field must match a regular expression
- `range`: numeric min/max bounds
- `unique`: field values must be unique across non-blank rows
- `cross_field`: compares two fields with `==`, `!=`, `>`, `>=`, `<`, or `<=`

## Tests

Run from the project root directory:

```bash
pytest
```

Expected: 25 tests collected, all passing. Tests use relative paths to `sample_data/` and `sample_rules/`, so pytest must be run from the project root.

## Project Layout

- `src/policy_dq/api.py`: public API used by tests and CLI
- `src/policy_dq/cli.py`: thin command layer
- `src/policy_dq/parsers`: CSV/JSON input loading
- `src/policy_dq/rules`: YAML/JSON/MCP rule loading
- `src/policy_dq/validators`: validation engine and validators
- `src/policy_dq/reporters`: console, JSON, and Markdown report generation
- `src/policy_dq/mcp`: simulated MCP-backed resources
- `tests/unit` and `tests/integration`: pytest coverage

## Assumptions and Limitations

- CSV values are parsed as strings; validators coerce values as needed.
- JSON input must be an array of objects or `{ "records": [...] }`.
- Simulated MCP is intentionally local and deterministic for assignment evaluation.
- The CLI intentionally avoids FastAPI and keeps business logic out of command functions.
