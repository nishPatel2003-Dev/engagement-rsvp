"""Flag history markers in current Markdown.

Scans `current_docs` for ISO and month-name dates, ISO and clock timestamps,
ruling phrases, commit hashes, B-IDs absent from the backlog, and roster names
(`people.txt` plus every `[[team.contributors]]` name in `factory.toml`).
The active sprint dir and the in-flight dir are out of scope through
`current_docs`; fenced code and the backlog `Source / owner` cell are skipped,
and a line that fullmatches a `history_allowlist.txt` entry is kept. In a
`[label](target)` link the target is skipped for every marker pattern while the
label and surrounding prose are still scanned. A date or timestamp joined by
`-`, `.` or `/` to a letter on either side is part of an external identifier -
a cloud table name, partition label or recorded run id - and is skipped.
Underscore joins never reach that rule: the marker patterns are anchored on a
word boundary, so an underscore-joined date is not a marker at all. Sprint and
day tokens belong to `sprint_refs`.
"""

from __future__ import annotations

import re
from pathlib import Path

from doc_tools.allowlist import is_allowed, load_allowlist, stale
from doc_tools.backlog import SOURCE_COLUMN, cell_spans
from doc_tools.findings import Finding
from doc_tools.config import contributors, layout
from doc_tools.layout import HISTORY_ALLOWLIST_REL, PEOPLE_REL, current_docs
from doc_tools.ratchet import level

CHECK = "history_markers"
ALLOWLIST_REL = HISTORY_ALLOWLIST_REL

_MONTHS = (
    r"Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|"
    r"Jul(?:y)?|Aug(?:ust)?|Sep(?:t(?:ember)?)?|Oct(?:ober)?|"
    r"Nov(?:ember)?|Dec(?:ember)?"
)

_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("ruling", re.compile(r"\bRuling\s*\([^)\n]*\)")),
    ("timestamp", re.compile(
        r"\b20\d{2}-\d{2}-\d{2}T\d{2}:\d{2}(?::\d{2}(?:\.\d+)?)?"
        r"(?:Z|[+-]\d{2}:?\d{2}|\s*(?:UTC|GMT))?\b")),
    ("date", re.compile(r"\b20\d{2}-\d{2}-\d{2}\b")),
    ("date", re.compile(rf"\b\d{{1,2}}\s+(?:{_MONTHS})\s+\d{{4}}\b")),
    ("date", re.compile(rf"\b(?:{_MONTHS})\s+\d{{1,2}},?\s+\d{{4}}\b")),
    ("timestamp", re.compile(r"\b\d{1,2}:\d{2}(?::\d{2})?\s*(?:UTC|GMT)\b")),
    ("commit hash", re.compile(r"`[0-9a-fA-F]{7,40}`")),
    ("B-ID", re.compile(r"\bB-\d+\b")),
    ("landed", re.compile(r"\blanded\b", re.IGNORECASE)),
    ("answered", re.compile(r"\bAnswered\b")),
)

_LINK_TARGET_RE = re.compile(r"\[[^\]]*\]\(([^)]*)\)")
_IDENTIFIER_BEFORE_RE = re.compile(r"[A-Za-z][-./]\Z")
_IDENTIFIER_AFTER_RE = re.compile(r"\A[-./][A-Za-z]")


def _read_text(path: Path) -> str | None:
    try:
        text = path.read_text(encoding="utf-8-sig", errors="replace")
    except OSError:
        return None
    return None if "\0" in text else text


def _backlog_ids(root: Path) -> set[str]:
    text = _read_text(root / layout(root).backlog)
    if text is None:
        return set()
    return set(re.findall(r"\bB-\d+\b", text))


def _roster(root: Path) -> list[str]:
    names: list[str] = []
    text = _read_text(root / PEOPLE_REL)
    if text is not None:
        names += [
            line.strip() for line in text.splitlines()
            if line.strip() and not line.lstrip().startswith("#")
        ]
    for person in contributors(root):
        name = str(person.get("name", "")).strip()
        if name:
            names.append(name)
    return list(dict.fromkeys(names))


def _patterns(roster: list[str]) -> list[tuple[str, re.Pattern[str]]]:
    patterns = list(_PATTERNS)
    for name in sorted(roster, key=len, reverse=True):
        patterns.append(("name", re.compile(rf"\b{re.escape(name)}\b")))
    return patterns


def _source_span(line: str) -> tuple[int, int] | None:
    stripped = line.lstrip()
    if not stripped.startswith("|"):
        return None
    offset = len(line) - len(stripped)
    spans = cell_spans(stripped)
    if len(spans) <= SOURCE_COLUMN:
        return None
    left, right = spans[SOURCE_COLUMN]
    return left + offset, right + offset


def _link_targets(line: str) -> list[tuple[int, int]]:
    """Spans of the URL target in each `[label](target)` link."""
    return [match.span(1) for match in _LINK_TARGET_RE.finditer(line)]


def _in_identifier(line: str, start: int, end: int) -> bool:
    """Whether a date or timestamp is joined to a letter as an identifier."""
    return bool(
        _IDENTIFIER_BEFORE_RE.search(line[:start])
        or _IDENTIFIER_AFTER_RE.match(line[end:])
    )


def _matches(
    line: str,
    patterns: list[tuple[str, re.Pattern[str]]],
    excluded: list[tuple[int, int]],
) -> list[tuple[str, str, int, int]]:
    accepted: list[tuple[int, int]] = []
    seen: set[tuple[str, str]] = set()
    found: list[tuple[str, str, int, int]] = []
    for kind, pattern in patterns:
        for match in pattern.finditer(line):
            start, end = match.span()
            if any(start >= a and end <= b for a, b in excluded):
                continue
            if kind in ("date", "timestamp") and _in_identifier(line, start, end):
                continue
            if any(start >= a and end <= b for a, b in accepted):
                continue
            key = (kind, match.group(0))
            if key in seen:
                continue
            seen.add(key)
            accepted.append((start, end))
            found.append((kind, match.group(0), start, end))
    return found


def check_history_markers(root: Path) -> list[Finding]:
    entries, findings = load_allowlist(root, ALLOWLIST_REL, CHECK)
    patterns = _patterns(_roster(root))
    backlog_ids = _backlog_ids(root)
    used: set[int] = set()
    backlog_rel = layout(root).backlog
    for path in current_docs(root):
        rel = path.relative_to(root).as_posix()
        text = _read_text(path)
        if text is None:
            continue
        in_fence = False
        for number, raw in enumerate(text.splitlines(), start=1):
            stripped = raw.lstrip()
            if stripped.startswith("```") or stripped.startswith("~~~"):
                in_fence = not in_fence
                continue
            if in_fence:
                continue
            index = is_allowed(entries, rel, raw)
            if index is not None:
                used.add(index)
                continue
            excluded = _link_targets(raw)
            source = _source_span(raw) if rel == backlog_rel else None
            if source is not None:
                excluded.append(source)
            for kind, match, _start, _end in _matches(raw, patterns, excluded):
                if kind == "B-ID" and match in backlog_ids:
                    continue
                findings.append(Finding(
                    level(CHECK), rel, f"line {number}: {kind} '{match}'"))
    findings.extend(stale(entries, used, ALLOWLIST_REL, CHECK))
    return findings
