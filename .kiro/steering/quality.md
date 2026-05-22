# Quality Steering

## Determinism

Sort findings by row, field, and rule id. Keep JSON output stable with sorted keys.

## Error Handling

Raise clear `ValueError` messages for unsupported input formats, malformed rules, unsupported operators, and unknown MCP sources.

## Test Expectations

Every validator type must have at least one direct unit test. CLI tests should assert exit codes and report files, not just command output.

## Documentation

Keep README examples runnable. Be honest about simulated MCP. Document Kiro usage accurately in KIRO_USAGE.md.
