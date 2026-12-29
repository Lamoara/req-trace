"""Command line. Exit codes: 0 all good, 1 open points, 2 wrong input."""

import argparse
import sys
from pathlib import Path

from req_trace.requirements import RequirementsError, parse_requirements
from req_trace.results import ResultsError, parse_results
from req_trace.trace import Status, build_trace


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="req-trace",
        description="Check which requirements are covered by unit tests that pass.",
    )
    parser.add_argument("requirements", type=Path, help="Markdown file with the requirements")
    parser.add_argument("results", type=Path, nargs="+", help="JUnit XML report(s)")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        requirements = parse_requirements(args.requirements.read_text(encoding="utf-8"))
        results = [r for path in args.results for r in parse_results(path.read_bytes())]
        trace = build_trace(requirements, results)
    except (OSError, UnicodeDecodeError, RequirementsError, ResultsError) as error:
        print(f"req-trace: {error}", file=sys.stderr)
        return 2

    counts = ", ".join(f"{trace.counts[s]} {s.lower()}" for s in Status if trace.counts[s])
    print(f"{len(trace.rows)} requirements: {counts}")
    print(f"{trace.coverage:.0f}% of the testable ones pass")
    for problem in trace.problems:
        print(f"  {problem}")
    return 1 if trace.problems else 0
