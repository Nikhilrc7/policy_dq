# Product Steering

## Purpose

`policy_dq` validates structured datasets against policy rules and produces audit-friendly reports.

## Target User

Data stewards, analysts, policy operations teams, and engineers who need repeatable quality checks before data handoff.

## Primary Use Case

Run a local CLI command against CSV or JSON data using version-controlled rules, then review console, JSON, and Markdown validation reports.

## Success Criteria

- A new user can run validation from the README examples.
- Failed data produces clear findings with row, field, rule, severity, message, and value.
- Rule files are simple enough for policy owners to read and maintain.
- Reports are deterministic and suitable for CI or manual review.
