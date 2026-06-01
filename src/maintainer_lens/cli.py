"""Command-line entrypoint for Maintainer Lens."""

from __future__ import annotations

import argparse
import sys

from .render import render_json, render_markdown
from .scanner import scan_repository
from .scoring import build_report


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build an evidence-backed maintainer health report for an OSS repository.")
    parser.add_argument("path", nargs="?", default=".", help="Repository path to inspect.")
    parser.add_argument("--project-name", help="Override the project name shown in the report.")
    parser.add_argument("--format", choices=("markdown", "json"), default="markdown", help="Output format.")
    parser.add_argument("--output", help="Write report to this path instead of stdout.")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv or sys.argv[1:])
    try:
        snapshot = scan_repository(args.path, project_name=args.project_name)
    except OSError as error:
        print(f"maintainer-lens: {error}", file=sys.stderr)
        return 2
    report = build_report(snapshot)
    output = render_json(report) if args.format == "json" else render_markdown(report)

    if args.output:
        with open(args.output, "w", encoding="utf-8") as handle:
            handle.write(output)
    else:
        print(output, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
