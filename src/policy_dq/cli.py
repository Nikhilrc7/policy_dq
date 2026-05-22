"""Thin CLI layer for policy_dq."""

from __future__ import annotations

import argparse
import sys
from typing import Sequence

from policy_dq.api import summarize_report, validate
from policy_dq.reporters.console import format_console_summary


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="policy-dq")
    subparsers = parser.add_subparsers(dest="command", required=True)

    validate_parser = subparsers.add_parser("validate", help="Validate a CSV or JSON file.")
    validate_parser.add_argument("input_file")
    validate_parser.add_argument("--rules", required=True, help="YAML/JSON rules file or mcp:// source.")
    validate_parser.add_argument("--output-dir", required=True)
    validate_parser.add_argument(
        "--fail-severity",
        choices=("info", "warning", "error", "critical"),
        default="error",
        help="Exit non-zero when findings are at or above this severity.",
    )

    summarize_parser = subparsers.add_parser("summarize", help="Print a summary from report.json.")
    summarize_parser.add_argument("report_json")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "validate":
            result = validate(
                input_file=args.input_file,
                rules_source=args.rules,
                output_dir=args.output_dir,
                fail_severity=args.fail_severity,  # type: ignore[arg-type]
            )
            print(format_console_summary(result.report))
            print(f"JSON report: {result.json_report_path}")
            print(f"Markdown report: {result.markdown_report_path}")
            return result.exit_code
        if args.command == "summarize":
            print(summarize_report(args.report_json))
            return 0
    except Exception as exc:  # pragma: no cover - argparse-level resilience
        print(f"policy-dq error: {exc}", file=sys.stderr)
        return 2
    parser.error("unknown command")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
