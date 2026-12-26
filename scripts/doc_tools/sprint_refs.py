"""Flag sprint and day references in current paths and text content.

Scans every tracked text file outside the exempt areas: the active sprint
dir, the in-flight dir, the archive (the corpus already skips it) and the
allowlist files, which must quote the identifiers they
allow. A match in a tracked path is reported at the path, except for a
closed sprint tree, whose paths belong to `archive_layout`. Content is
reported per line for every format; in a code file the lines `prose` reads
as comment or docstring are its own, so a token there is never reported
twice. In the backlog the pulled-into, timing and source cells are
skipped, and a line that fullmatches a `sprint_refs_allowlist.txt` entry is
kept. A Sprint Team header row (`sprint_team.HEADER_ROW`) is a column
schema, not a reference, and is skipped. The generic words `Task N`, `Step N` and `round N` report only on a
line that also names a sprint, day or phase, and so does a bare `D<digits>`
decision tag; entries that match nothing are reported for deletion.
"""

from __future__ import annotations

import re
from pathlib import Path

from doc_tools.allowlist import is_allowed, load_allowlist, stale
from doc_tools.backlog import (
    PULLED_INTO_COLUMN,
    SOURCE_COLUMN,
    TIMING_COLUMN,
    cell_spans,
)
from doc_tools.budgets import active_sprint, active_sprint_dir, is_legacy
from doc_tools.findings import Finding
from doc_tools.config import layout
from doc_tools.layout import (
    ARCHIVE_TARGETS_ALLOWLIST_REL,
    ARCHIVE_INBOUND_ALLOWLIST_REL,
    HISTORY_ALLOWLIST_REL,
    IN_FLIGHT_ALLOWLIST_REL,
    PROSE_ALLOWLIST_REL,
    SECRETS_ALLOWLIST_REL,
    SPRINT_REFS_ALLOWLIST_REL,
    tracked_text_files,
)
from doc_tools.prose import reported_lines_from_text
from doc_tools.ratchet import level
from doc_tools.sprint_team import HEADER_ROW

CHECK = "sprint_refs"
ALLOWLIST_REL = SPRINT_REFS_ALLOWLIST_REL

# The prose check's task tokens plus the day and phase names used in paths.
# A joined token carries no trailing word boundary so `day01_x.py` and
# `create_tables.py` each read as one token; the digit runs stay at
# two digits and reject a third so a long record id is not a task token.
_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("sprint", re.compile(r"\bSprint[- ]\d{1,2}\b", re.IGNORECASE)),
    ("sprint", re.compile(r"\bsprint\d{1,2}(?!\d)")),
    ("day", re.compile(r"\bDay[- ]\d{1,2}\b", re.IGNORECASE)),
    ("day", re.compile(r"\bday\d{1,2}(?!\d)")),
    ("phase", re.compile(r"\bphase\d{1,2}(?!\d)")),
    ("task", re.compile(r"\bT\d{1,2}\b")),
    ("task", re.compile(r"\bD\d{1,2}[a-z]?\b")),
    ("procedure", re.compile(r"\bTask[- ]\d{1,2}\b", re.IGNORECASE)),
    ("procedure", re.compile(r"\bStep[- ]\d{1,2}\b", re.IGNORECASE)),
    ("procedure", re.compile(r"\bround[- ]\d{1,2}\b", re.IGNORECASE)),
)

_BARE_DECISION = re.compile(r"D\d{1,2}")
_LETTERED_TASK = re.compile(r"D\d{1,2}[a-z]")


def _read_text(path: Path) -> str | None:
    try:
        text = path.read_text(encoding="utf-8-sig", errors="replace")
    except OSError:
        return None
    return None if "\0" in text else text


def _under(path: Path, base: Path | None) -> bool:
    return base is not None and (path == base or base in path.parents)


def _exempt(root: Path, rel: str, active_dir: Path | None) -> bool:
    if rel == ALLOWLIST_REL:
        return True
    if rel == IN_FLIGHT_ALLOWLIST_REL:
        return True
    if rel in (ARCHIVE_INBOUND_ALLOWLIST_REL, ARCHIVE_TARGETS_ALLOWLIST_REL):
        return True
    if rel in (PROSE_ALLOWLIST_REL, HISTORY_ALLOWLIST_REL, SECRETS_ALLOWLIST_REL):
        return True
    in_flight = layout(root).in_flight
    if rel == in_flight or rel.startswith(in_flight + "/"):
        return True
    return _under(root / rel, active_dir)


def _has_context(found: list[tuple[str, str, int, int]]) -> bool:
    """Whether a line names a sprint, day, phase or lettered task id."""
    return any(
        kind in ("sprint", "day", "phase") or _LETTERED_TASK.fullmatch(token)
        for kind, token, _start, _end in found
    )


def _reportable(
    item: tuple[str, str, int, int], context: bool
) -> bool:
    """Whether a match survives; procedure and bare decision tags need context."""
    kind, token = item[0], item[1]
    if context:
        return True
    if kind == "procedure":
        return False
    return not _BARE_DECISION.fullmatch(token)


def _is_time_of_day(line: str, token: str, end: int) -> bool:
    """A `T`-prefixed token opening a clock time, as in an ISO timestamp."""
    return (
        token.startswith("T")
        and line[end:end + 1] == ":"
        and line[end + 1:end + 2].isdigit()
    )


def _matches(
    line: str, excluded: list[tuple[int, int]]
) -> list[tuple[str, str, int, int]]:
    accepted: list[tuple[int, int]] = []
    seen: set[tuple[str, str]] = set()
    found: list[tuple[str, str, int, int]] = []
    for kind, pattern in _PATTERNS:
        for match in pattern.finditer(line):
            start, end = match.span()
            if any(start >= a and end <= b for a, b in excluded):
                continue
            if _is_time_of_day(line, match.group(0), end):
                continue
            if any(start >= a and end <= b for a, b in accepted):
                continue
            key = (kind, match.group(0))
            if key in seen:
                continue
            seen.add(key)
            accepted.append((start, end))
            found.append((kind, match.group(0), start, end))
    context = _has_context(found)
    return [item for item in found if _reportable(item, context)]


def _backlog_cells(line: str) -> list[tuple[int, int]]:
    """Spans of the pulled-into, timing and source cells in a backlog row."""
    stripped = line.lstrip()
    if not stripped.startswith("| B-"):
        return []
    offset = len(line) - len(stripped)
    spans = cell_spans(stripped)
    kept: list[tuple[int, int]] = []
    for column in (PULLED_INTO_COLUMN, TIMING_COLUMN, SOURCE_COLUMN):
        if column < len(spans):
            left, right = spans[column]
            kept.append((left + offset, right + offset))
    return kept


def check_sprint_refs(root: Path) -> list[Finding]:
    entries, findings = load_allowlist(root, ALLOWLIST_REL, CHECK)
    used: set[int] = set()
    active = active_sprint(root)
    active_dir = active_sprint_dir(root)
    backlog_rel = layout(root).backlog
    for rel in tracked_text_files(root):
        if _exempt(root, rel, active_dir):
            continue
        if not is_legacy(rel, active, root):
            for kind, token, _start, _end in _matches(rel, []):
                findings.append(Finding(
                    level(CHECK), rel, f"path: {kind} '{token}'"))
        path = root / rel
        text = _read_text(path)
        if text is None:
            continue
        prose_lines = reported_lines_from_text(path, text)
        for number, raw in enumerate(text.splitlines(), start=1):
            if number in prose_lines:
                continue
            if HEADER_ROW.match(raw):
                continue
            index = is_allowed(entries, rel, raw)
            if index is not None:
                used.add(index)
                continue
            excluded = _backlog_cells(raw) if rel == backlog_rel else []
            for kind, token, _start, _end in _matches(raw, excluded):
                findings.append(Finding(
                    level(CHECK), rel, f"line {number}: {kind} '{token}'"))
    findings.extend(stale(entries, used, ALLOWLIST_REL, CHECK))
    return findings
