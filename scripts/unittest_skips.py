"""Run a unittest discovery suite and write its skips to a TSV report.

The regression gate's Python suite steps run this script in place of
``python -m unittest discover``: discovery, output and exit codes behave the
same, but the skips also land in a machine-readable file, so a reviewer never
has to re-run a suite to classify them. Before discovery, ``sys.path[0]``
(this script's directory) is replaced with the current directory to mirror
``python -m``; discovery uses ``unittest.defaultTestLoader.discover`` and the
suite runs on ``unittest.TextTestRunner(verbosity=1)`` — same dots, failure
tracebacks and "Ran N tests ... OK/FAILED" summary on stderr. Exit codes
match ``python -m unittest``: 0 when the suite ran and passed, 5 when it ran
no tests, 1 otherwise.

The TSV report (``--skips-out``, always written, UTF-8 with LF newlines) has
the header line ``test_id<TAB>reason`` followed by one row per entry of
``result.skipped``: the test id and its skip reason collapsed to a single
line (whitespace runs become spaces), with tabs in either field replaced by
spaces, so every skip occupies exactly one row. Expected failures are not
skips and are not reported.
"""

from __future__ import annotations

import argparse
import os
import sys
import unittest
from pathlib import Path


def parse_args(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Run a unittest discovery suite like 'python -m unittest "
            "discover' and write the skipped tests to a TSV file "
            "(test_id<TAB>reason)."
        )
    )
    parser.add_argument(
        "-s", "--start-directory", required=True,
        help="directory to start discovery from",
    )
    parser.add_argument(
        "-p", "--pattern", default="test*.py",
        help='test file pattern (default: "test*.py")',
    )
    parser.add_argument(
        "-t", "--top-level-directory", default=None,
        help="top-level project directory (default: the start directory)",
    )
    parser.add_argument(
        "--skips-out", default=os.environ.get("GATE_SKIPS_OUT") or None,
        help="path of the TSV skip report (always written; default: $GATE_SKIPS_OUT, set by the gate)",
    )
    args = parser.parse_args(argv)
    if not args.skips_out:
        parser.error("--skips-out is required when GATE_SKIPS_OUT is not set")
    return args


def skips_filename(step_log_name: str) -> str:
    """The TSV name for a step log name ("step_<id>.log" -> "step_<id>.skips.tsv")."""
    return step_log_name.removesuffix(".log") + ".skips.tsv"


def _one_line(value: object) -> str:
    """Collapse a field to one TSV-safe line: no newlines, no tabs."""
    return " ".join(str(value).split())


def write_skips(skips_out: Path, skipped: list) -> None:
    """Write the header plus one row per skipped test; shape never varies."""
    rows = ["test_id\treason"]
    for test, reason in skipped:
        rows.append(f"{_one_line(test.id())}\t{_one_line(reason)}")
    skips_out.write_text(
        "\n".join(rows) + "\n", encoding="utf-8", newline="\n"
    )


def main(argv: list[str] | None = None) -> int:
    args = parse_args(sys.argv[1:] if argv is None else argv)
    # Mirror `python -m unittest`: discovery imports from the current
    # directory, not from this script's directory (the implicit sys.path[0]).
    sys.path[0] = os.getcwd()
    suite = unittest.defaultTestLoader.discover(
        args.start_directory,
        pattern=args.pattern,
        top_level_dir=args.top_level_directory,
    )
    result = unittest.TextTestRunner(verbosity=1).run(suite)
    write_skips(Path(args.skips_out), result.skipped)
    if result.testsRun == 0:
        return 5
    if result.wasSuccessful():
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
