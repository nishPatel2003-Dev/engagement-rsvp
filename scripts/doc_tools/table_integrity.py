"""Blank-line-in-table guard for the doc check.

Flags blank lines whose surrounding rows are markdown table rows (one WARN
per blank line; it renders the table as two). Separator-row neighbours,
fenced blocks (paired CommonMark-style ``` and ~~~ markers; an unclosed
fence runs to end of file) and a following table's header row are exempt,
and closed-sprint files report INFO through the legacy path. Runs read-only
over the doc corpus.
"""

from __future__ import annotations

import re
from pathlib import Path

from doc_tools.budgets import active_sprint, doc_files, is_legacy
from doc_tools.findings import Finding

# `|` + dashes/colons/spaces + `|`, with pipes allowed between columns and at
# least one dash so an empty-cells content row (`| | |`) is not a separator.
_SEPARATOR_ROW = re.compile(r"^\|[|\s:-]*-[|\s:-]*\|$")
_TICK = "`"
_TILDE = "~"


def is_separator_row(line: str) -> bool:
    """True for a `|---|:---:|` separator row (dashes, colons, spaces)."""
    return bool(_SEPARATOR_ROW.fullmatch(line.strip()))


def _fence_opener(line: str) -> tuple[str, int] | None:
    """(fence char, run length) when the trimmed line opens a ``` / ~~~ fence."""
    stripped = line.strip()
    char = stripped[:1]
    if char not in (_TICK, _TILDE):
        return None
    run = len(stripped) - len(stripped.lstrip(char))
    if run < 3:
        return None
    if char == _TICK and _TICK in stripped[run:]:
        return None
    return (char, run)


def _is_fence_closer(line: str, fence_char: str, fence_run: int) -> bool:
    """True for a same-char run at least as long as the opener, nothing after."""
    stripped = line.strip()
    if not stripped.startswith(fence_char):
        return False
    run = len(stripped) - len(stripped.lstrip(fence_char))
    return run >= fence_run and not stripped[run:]


def _splits_table(lines: list[str], run: list[int]) -> bool:
    """True when the blank-run severs a table's row sequence."""
    first, last = run[0], run[-1]
    if first == 0 or last == len(lines) - 1:
        return False
    prev, nxt = lines[first - 1].strip(), lines[last + 1].strip()
    if not (prev.startswith("|") and nxt.startswith("|")):
        return False
    if is_separator_row(prev) or is_separator_row(nxt):
        return False
    # A separator row under the next row makes it a following table's header.
    next_is_following_table_header = (
        last + 2 < len(lines) and is_separator_row(lines[last + 2]))
    return not next_is_following_table_header


def find_table_blank_lines(text: str, rel: str) -> list[Finding]:
    """One WARN per blank line between two table rows; rel is the reported path."""
    findings: list[Finding] = []
    lines = text.splitlines()
    in_fence = False
    fence_char = ""
    fence_run = 0
    runs: list[list[int]] = []
    run: list[int] = []
    for n, line in enumerate(lines):
        if line.strip():
            if in_fence:
                if _is_fence_closer(line, fence_char, fence_run):
                    in_fence = False
            else:
                opener = _fence_opener(line)
                if opener is not None:
                    fence_char, fence_run = opener
                    in_fence = True
            if run:
                runs.append(run)
                run = []
        elif not in_fence:
            run.append(n)
    if run:
        runs.append(run)
    for run in runs:
        if _splits_table(lines, run):
            findings.extend(
                Finding(
                    "WARN", rel,
                    f"line {n + 1}: blank line between two table rows (splits the table)")
                for n in run)
    return findings


def check_table_integrity(root: Path) -> list[Finding]:
    """Blank lines inside markdown tables; closed-sprint files report INFO."""
    active = active_sprint(root)
    findings: list[Finding] = []
    for path in doc_files(root):
        rel = path.relative_to(root).as_posix()
        for finding in find_table_blank_lines(
            path.read_text(encoding="utf-8", errors="replace"), rel
        ):
            level = "INFO" if is_legacy(rel, active, root) else finding.level
            findings.append(Finding(level, rel, finding.message))
    return findings
