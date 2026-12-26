"""CLI: one doc check over all registered checks.

Mechanical replacement for hand-run byte checks: budgets, links and anchors,
consistency, history separation, skills, security and capacity. Read-only,
offline. The repo root is the nearest directory holding `factory.toml`.
Optional-module checks (for example the data-safety module's
`doc_tools/data_corpus.py`) register themselves by being present.
"""

from __future__ import annotations

import argparse
import importlib
import json
import sys
from pathlib import Path

from doc_tools.archive import check_archive_layout, check_live_in_history
from doc_tools.budgets import check_budgets, check_legacy_baseline, in_baseline, legacy_count
from doc_tools.config import ConfigError, default_root, load
from doc_tools.consistency import (
    check_backlog,
    check_brief_sync,
    check_journey_ids,
    check_log_rows,
    check_plan_close_sections,
    check_sections,
    check_strays,
)
from doc_tools.filler import check_filler
from doc_tools.findings import Finding
from doc_tools.headers import check_entry_points, check_ownership_headers
from doc_tools.history_markers import check_history_markers
from doc_tools.links import check_links
from doc_tools.navigation import check_navigation
from doc_tools.policy import check_mutable_status, check_policy_numbers
from doc_tools.prose import check_prose
from doc_tools.required_docs import check_required_docs
from doc_tools.scope import scanned_files
from doc_tools.secrets import check_secrets
from doc_tools.skills import check_skills
from doc_tools.slots import check_slots
from doc_tools.sprint_refs import check_sprint_refs
from doc_tools.sprint_team import check_sprint_team
from doc_tools.table_integrity import check_table_integrity

CHECKS: list = [check_required_docs, check_budgets, check_links, check_backlog, check_brief_sync, check_sections, check_strays, check_log_rows, check_plan_close_sections, check_journey_ids, check_filler, check_prose, check_navigation, check_skills, check_table_integrity, check_history_markers, check_sprint_refs, check_policy_numbers, check_mutable_status, check_archive_layout, check_live_in_history, check_ownership_headers, check_entry_points, check_sprint_team, check_secrets, check_slots, check_legacy_baseline]

# (module, function) pairs shipped by optional modules; absent means not installed.
OPTIONAL_CHECKS: tuple[tuple[str, str], ...] = (
    ("doc_tools.data_corpus", "check_data_corpus"),
)


def optional_checks() -> list:
    found = []
    for module_name, func in OPTIONAL_CHECKS:
        try:
            module = importlib.import_module(module_name)
        except ModuleNotFoundError as exc:
            if exc.name == module_name:
                continue
            raise
        found.append(getattr(module, func))
    return found


def check_names() -> list[str]:
    return [c.__name__.removeprefix("check_") for c in CHECKS + optional_checks()]


# Checks a legacy-baseline path never demotes: secrets always bind, the README
# entry-points and required-docs checks judge the factory's own surface, and
# links demotes itself (an adopted README's factory block must still resolve).
LEGACY_EXEMPT = frozenset({"secrets", "entry_points", "required_docs", "links"})


def _demote_legacy(name: str, findings: list[Finding], root: Path) -> list[Finding]:
    """FAIL/WARN on a legacy-baseline path reports INFO (pre-existing docs)."""
    if name in LEGACY_EXEMPT:
        return findings
    return [
        Finding("INFO", f.path, f"legacy: {f.message}")
        if f.level != "INFO" and in_baseline(f.path, root) else f
        for f in findings
    ]


def run_named_checks(root: Path, only: list[str] | None = None) -> list[tuple[str, Finding]]:
    """`(check name, finding)` pairs after legacy demotion."""
    selected = [
        c for c in CHECKS + optional_checks()
        if not only or c.__name__.removeprefix("check_") in only
    ]
    pairs: list[tuple[str, Finding]] = []
    for check in selected:
        name = check.__name__.removeprefix("check_")
        pairs += [(name, f) for f in _demote_legacy(name, check(root), root)]
    return pairs


def run_checks(root: Path, only: list[str] | None = None) -> list[Finding]:
    return [finding for _name, finding in run_named_checks(root, only)]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Project doc check.")
    parser.add_argument("--root", default=None, help="project root to check (default: nearest factory.toml)")
    parser.add_argument("--verbose", action="store_true", help="list INFO findings")
    parser.add_argument(
        "--only", action="append", default=[], metavar="CHECK",
        help="run only this check (repeatable), e.g. --only secrets")
    parser.add_argument(
        "--json", action="store_true",
        help="print every finding as a JSON list of {level, path, message, check}")
    parser.add_argument(
        "--scanned-files", action="store_true",
        help="print the files the checks scan as a JSON list (legacy baseline candidates) and exit")
    args = parser.parse_args(argv)
    unknown = sorted(set(args.only) - set(check_names()))
    if unknown:
        parser.error(f"unknown check(s): {', '.join(unknown)}; known: {', '.join(check_names())}")
    root = Path(args.root).resolve() if args.root else default_root()

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    try:
        load(root)
    except ConfigError as exc:
        if args.json:
            print(json.dumps([{"level": "FAIL", "path": "factory.toml", "message": str(exc), "check": "config"}]))
            return 2
        print(f"FAIL factory.toml: {exc}")
        print("doc check: config invalid, checks not run")
        return 2

    if args.scanned_files:
        print(json.dumps(scanned_files(root)))
        return 0

    named = run_named_checks(root, args.only or None)
    findings = [finding for _name, finding in named]
    if args.json:
        print(json.dumps([
            {"level": f.level, "path": f.path, "message": f.message, "check": name}
            for name, f in named
        ], indent=1))
        return 1 if any(f.level == "FAIL" for f in findings) else 0
    fails = [f for f in findings if f.level == "FAIL"]
    warns = [f for f in findings if f.level == "WARN"]
    infos = [f for f in findings if f.level == "INFO"]

    for finding in fails:
        print(f"FAIL {finding.path}: {finding.message}")
    for finding in warns:
        print(f"WARN {finding.path}: {finding.message}")
    if infos:
        print(f"INFO x{len(infos)} (use --verbose to list)")
        if args.verbose:
            for finding in infos:
                print(f"INFO {finding.path}: {finding.message}")

    legacy = legacy_count(root)
    print(f"doc check: {len(fails)} FAIL, {len(warns)} WARN, {legacy} legacy")
    if fails:
        return 1
    print("doc check passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
