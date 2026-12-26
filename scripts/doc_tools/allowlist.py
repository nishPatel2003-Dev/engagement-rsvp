"""Reasoned allowlists shared by the doc checks.

File format: one entry per line as relpath<TAB>regex<TAB>reason. Blank lines
and lines starting with # are ignored. A subject line is allowed when an
entry's relpath matches and re.fullmatch(regex, text) matches it. The three
fields are trimmed; an empty relpath, regex or first reason field is
malformed. A reason may contain further tabs once its first field is not
blank. Malformed entries and entries that match nothing are findings at the
owning check's registered severity.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from doc_tools.findings import Finding
from doc_tools.ratchet import level


@dataclass(frozen=True)
class AllowEntry:
    relpath: str
    line: int
    pattern: re.Pattern[str]
    reason: str


def load_allowlist(
    root: Path, rel: str, check: str = "history_markers"
) -> tuple[list[AllowEntry], list[Finding]]:
    """Entries and malformed-entry findings for the allowlist file `rel`.

    `check` names the owning check so its registered severity sets the
    findings' level. A missing file yields no entries and no findings.
    """
    entries: list[AllowEntry] = []
    findings: list[Finding] = []
    try:
        text = (root / rel).read_text(encoding="utf-8", errors="replace")
    except OSError:
        return entries, findings
    for number, line in enumerate(text.splitlines(), start=1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        fields = line.split("\t", 2)
        if len(fields) < 2:
            findings.append(Finding(
                level(check),
                rel,
                f"line {number}: expected relpath<TAB>regex<TAB>reason",
            ))
            continue
        if len(fields) < 3:
            findings.append(Finding(
                level(check), rel, f"line {number}: missing reason"))
            continue
        relpath, regex, rest = fields
        if not relpath.strip():
            findings.append(Finding(
                level(check), rel, f"line {number}: missing relpath"))
            continue
        if not regex.strip():
            findings.append(Finding(
                level(check), rel, f"line {number}: missing regex"))
            continue
        if not rest.split("\t", 1)[0].strip():
            findings.append(Finding(
                level(check), rel, f"line {number}: missing reason"))
            continue
        try:
            pattern = re.compile(regex.strip())
        except re.error as exc:
            findings.append(Finding(
                level(check), rel, f"line {number}: invalid regex ({exc})"))
            continue
        entries.append(AllowEntry(
            relpath.strip(), number, pattern, rest.strip()))
    return entries, findings


def is_allowed(
    entries: list[AllowEntry], relpath: str, text: str
) -> int | None:
    """Index of the first entry whose relpath and regex fullmatch `text`."""
    for index, entry in enumerate(entries):
        if entry.relpath == relpath and entry.pattern.fullmatch(text):
            return index
    return None


def stale(
    entries: list[AllowEntry], used: set[int], rel: str, check: str
) -> list[Finding]:
    """Findings for entries never used, at the check's registered severity."""
    return [
        Finding(
            level(check),
            rel,
            f"line {entry.line}: stale entry '{entry.pattern.pattern}' for "
            f"{entry.relpath} matches nothing; delete the entry",
        )
        for index, entry in enumerate(entries)
        if index not in used
    ]
