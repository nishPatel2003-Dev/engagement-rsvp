"""Archive layout and history-routing checks.

`check_archive_layout` keeps history out of the live tree: a closed sprint
directory and a delivered spec or plan belong under `archive/`, an archived
Markdown file must appear in the path map, and a link inside the archive must
resolve or name a documented removal. `check_live_in_history` rejects a
current doc that routes a rule into the archive instead of the current owner.

Read-only; findings carry the registered severity of their own check. The
path map, its loader and `MapEntry` are owned here so the move tool and the
checks read one contract.
"""

from __future__ import annotations

import posixpath
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from doc_tools.allowlist import is_allowed, load_allowlist, stale
from doc_tools.backlog import split_cells
from doc_tools.budgets import active_sprint, active_sprint_dir, is_legacy
from doc_tools.findings import Finding
from doc_tools.config import layout
from doc_tools.layout import (
    ARCHIVE_TARGETS_ALLOWLIST_REL,
    ARCHIVE_INBOUND_ALLOWLIST_REL,
    IN_FLIGHT_ALLOWLIST_REL,
    README_REL,
    current_docs,
    tracked_files,
)
from doc_tools.links import extract_links, resolve_target
from doc_tools.ratchet import level

CHECK_LAYOUT = "archive_layout"
CHECK_LIVE = "live_in_history"
ALLOWLIST_REL = ARCHIVE_INBOUND_ALLOWLIST_REL
LINK_ALLOWLIST_REL = ARCHIVE_TARGETS_ALLOWLIST_REL

MapKind = Literal["move", "legacy", "removed"]
_MAP_KINDS = frozenset({"move", "legacy", "removed"})
_OPEN_STATUSES = frozenset({"open", "pulled"})

_SPRINT_DIR = re.compile(r"^sprint(\d+)$")
_HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
_ENTRY_POINTS = "Documentation entry points"
_AGENTS_REL = "AGENTS.md"


@dataclass(frozen=True)
class MapEntry:
    """One old-to-new path row of `archive/path_map.tsv`."""

    old: str
    new: str
    kind: MapKind


def load_path_map(root: Path) -> list[MapEntry]:
    """Path-map rows; the header line is skipped and a malformed row raises.

    A missing map yields no entries, which lets a pre-migration tree check
    cleanly. A directory prefix keeps its trailing slash in either column.
    """
    rel = layout(root).path_map
    path = root / rel
    try:
        text = path.read_text(encoding="utf-8-sig", errors="replace")
    except OSError:
        return []
    return parse_path_map(text, rel)


def parse_path_map(text: str, label: str = "path_map.tsv") -> list[MapEntry]:
    """Path-map rows from header-plus-rows text.

    The header line is optional and a malformed row raises. A directory
    prefix keeps its trailing slash in either column. The move tool reads an
    arbitrary map file through this helper; `load_path_map` wraps it for the
    project tree.
    """
    entries: list[MapEntry] = []
    header_pending = True
    for number, line in enumerate(text.splitlines(), start=1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        fields = line.split("\t")
        if header_pending:
            header_pending = False
            if [field.strip() for field in fields] == ["old", "new", "kind"]:
                continue
        if len(fields) != 3:
            raise ValueError(
                f"{label} line {number}: expected old<TAB>new<TAB>kind")
        old, new, kind = (field.strip() for field in fields)
        if not old:
            raise ValueError(f"{label} line {number}: missing old path")
        if kind not in _MAP_KINDS:
            raise ValueError(
                f"{label} line {number}: unknown kind '{kind}'")
        if kind == "removed":
            if new != "-":
                raise ValueError(
                    f"{label} line {number}: a removed entry needs '-'")
        elif not new or new == "-":
            raise ValueError(
                f"{label} line {number}: a {kind} entry needs a new path")
        entries.append(MapEntry(old, new, kind))
    return entries


def check_archive_layout(root: Path) -> list[Finding]:
    """Layout, path-map coverage and archive-link findings, plus one INFO when absent."""
    findings: list[Finding] = []
    lay = layout(root)
    active = active_sprint_dir(root)
    findings.extend(_sprint_dir_findings(root, active))
    try:
        entries = load_path_map(root)
    except ValueError as exc:
        findings.append(Finding(level(CHECK_LAYOUT), lay.path_map, str(exc)))
        entries = []
    findings.extend(_in_flight_findings(root, active))
    archive = root / lay.archive
    if not archive.is_dir():
        findings.append(Finding(
            "INFO",
            lay.archive,
            f"{lay.archive}/ is absent; history is not yet separated from the live tree",
        ))
        return findings
    new_paths = [
        entry.new for entry in entries
        if entry.kind != "removed" and entry.new not in ("", "-")
    ]
    removed = [entry.old for entry in entries if entry.kind == "removed"]
    findings.extend(_archive_file_findings(root, new_paths))
    link_entries, link_findings = load_allowlist(root, LINK_ALLOWLIST_REL, CHECK_LAYOUT)
    findings.extend(link_findings)
    used: set[int] = set()
    findings.extend(_archive_link_findings(root, removed, link_entries, used))
    findings.extend(stale(link_entries, used, LINK_ALLOWLIST_REL, CHECK_LAYOUT))
    return findings


def check_live_in_history(root: Path) -> list[Finding]:
    """One finding per current-doc link into `archive/`, minus the exemptions."""
    entries, findings = load_allowlist(root, ALLOWLIST_REL, CHECK_LIVE)
    used: set[int] = set()
    active = active_sprint(root)
    archive_rel = layout(root).archive
    for path in current_docs(root):
        rel = path.relative_to(root).as_posix()
        if is_legacy(rel, active, root):
            continue
        text = _read_text(path)
        if text is None:
            continue
        lines = text.splitlines()
        exempt_lines = (
            _entry_point_lines(lines) if rel == README_REL else set()
        )
        for number, target in extract_links(text):
            raw = lines[number - 1]
            if rel == README_REL and number in exempt_lines:
                continue
            if rel == _AGENTS_REL and _is_history_row(raw):
                continue
            index = is_allowed(entries, rel, raw)
            if index is not None:
                used.add(index)
                continue
            file_part = target.partition("#")[0]
            if not file_part:
                continue
            normalised = _normalise(rel, file_part)
            if normalised is not None and _under(normalised, archive_rel):
                findings.append(Finding(
                    level(CHECK_LIVE),
                    rel,
                    f"line {number}: link into history {target}",
                ))
    findings.extend(stale(entries, used, ALLOWLIST_REL, CHECK_LIVE))
    return findings


def _sprint_dir_findings(root: Path, active: Path | None) -> list[Finding]:
    docs = root / layout(root).docs
    if not docs.is_dir():
        return []
    findings: list[Finding] = []
    for path in sorted(docs.iterdir()):
        if not path.is_dir() or not _SPRINT_DIR.match(path.name):
            continue
        if active is not None and path == active:
            continue
        rel = path.relative_to(root).as_posix()
        findings.append(Finding(
            level(CHECK_LAYOUT),
            rel,
            "closed sprint directory outside archive/; move it to history",
        ))
    return findings


def _in_flight_findings(root: Path, active: Path | None) -> list[Finding]:
    linked = _in_flight_links(root, active)
    allow, findings = _load_in_flight_allowlist(root)
    used: set[str] = set()
    base = root / layout(root).in_flight
    if base.is_dir():
        for path in sorted(base.rglob("*.md")):
            rel = path.relative_to(root).as_posix()
            if rel in linked:
                if rel in allow:
                    used.add(rel)
                continue
            if rel in allow:
                used.add(rel)
                continue
            findings.append(Finding(
                level(CHECK_LAYOUT),
                rel,
                "superpowers file is neither in flight nor archived; move it to history",
            ))
    for rel, number in allow.items():
        if rel not in used:
            findings.append(Finding(
                level(CHECK_LAYOUT),
                IN_FLIGHT_ALLOWLIST_REL,
                f"line {number}: stale entry '{rel}' matches no in-flight file; delete the entry",
            ))
    return findings


def _archive_file_findings(root: Path, new_paths: list[str]) -> list[Finding]:
    findings: list[Finding] = []
    lay = layout(root)
    for path in sorted((root / lay.archive).rglob("*.md")):
        rel = path.relative_to(root).as_posix()
        if rel == lay.archive_index:
            continue
        if _covered(rel, new_paths):
            continue
        findings.append(Finding(
            level(CHECK_LAYOUT),
            rel,
            "archived file is absent from path_map.tsv's new column",
        ))
    return findings


def _archive_link_findings(
    root: Path,
    removed: list[str],
    allow: list,
    used: set[int],
) -> list[Finding]:
    """Unresolved links in tracked archive docs, or a documented removal.

    An untracked archive doc is skipped: it is absent in a fresh clone, so its
    links must not produce findings that depend on the local working tree. This
    mirrors the target-side rule in `_tracked`.
    """
    findings: list[Finding] = []
    tracked = set(tracked_files(root))
    for path in sorted((root / layout(root).archive).rglob("*.md")):
        rel = path.relative_to(root).as_posix()
        if rel not in tracked:
            continue
        text = _read_text(path)
        if text is None:
            continue
        lines = text.splitlines()
        for number, target in extract_links(text):
            file_part = target.partition("#")[0]
            if not file_part:
                continue
            resolved = resolve_target(root, rel, file_part)
            if resolved is not None and _tracked(resolved, tracked):
                continue
            normalised = _normalise(rel, file_part)
            if normalised is not None and _covered(normalised, removed):
                continue
            index = is_allowed(allow, rel, lines[number - 1])
            if index is not None:
                used.add(index)
                continue
            findings.append(Finding(
                level(CHECK_LAYOUT),
                rel,
                f"line {number}: unresolved link target {target}",
            ))
    return findings


def _in_flight_links(root: Path, active: Path | None) -> set[str]:
    linked: set[str] = set()
    in_flight = layout(root).in_flight
    if active is not None and active.is_dir():
        for path in sorted(active.rglob("*.md")):
            rel = path.relative_to(root).as_posix()
            text = _read_text(path)
            if text is not None:
                linked.update(_in_flight_targets(root, rel, text, in_flight))
    linked.update(_backlog_open_targets(root, in_flight))
    return linked


def _in_flight_targets(
    root: Path, source_rel: str, text: str, in_flight: str
) -> set[str]:
    targets: set[str] = set()
    for _number, target in extract_links(text):
        file_part = target.partition("#")[0]
        if not file_part:
            continue
        rel = resolve_target(root, source_rel, file_part)
        if rel is None:
            rel = _normalise(source_rel, file_part)
        if rel is not None and _under(rel, in_flight):
            targets.add(rel)
    return targets


def _backlog_open_targets(root: Path, in_flight: str) -> set[str]:
    backlog_rel = layout(root).backlog
    text = _read_text(root / backlog_rel)
    if text is None:
        return set()
    targets: set[str] = set()
    for line in text.splitlines():
        if not line.startswith("| B-"):
            continue
        cells = split_cells(line)
        if len(cells) < 4 or cells[3].strip().lower() not in _OPEN_STATUSES:
            continue
        targets.update(_in_flight_targets(root, backlog_rel, line, in_flight))
    return targets


def _load_in_flight_allowlist(
    root: Path,
) -> tuple[dict[str, int], list[Finding]]:
    """Allowlisted in-flight paths and their malformed-entry findings."""
    entries: dict[str, int] = {}
    findings: list[Finding] = []
    path = root / IN_FLIGHT_ALLOWLIST_REL
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return entries, findings
    for number, line in enumerate(text.splitlines(), start=1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        fields = line.split("\t", 1)
        rel = fields[0].strip()
        if not rel:
            findings.append(Finding(
                level(CHECK_LAYOUT),
                IN_FLIGHT_ALLOWLIST_REL,
                f"line {number}: missing relpath",
            ))
            continue
        if len(fields) < 2 or not fields[1].strip():
            findings.append(Finding(
                level(CHECK_LAYOUT),
                IN_FLIGHT_ALLOWLIST_REL,
                f"line {number}: missing reason",
            ))
            continue
        entries[rel] = number
    return entries, findings


def _entry_point_lines(lines: list[str]) -> set[int]:
    """Line numbers inside the README entry-points section."""
    inside = False
    numbers: set[int] = set()
    for number, line in enumerate(lines, start=1):
        match = _HEADING.match(line)
        if match:
            depth = len(match.group(1))
            title = match.group(2).strip()
            if inside and depth <= 2:
                inside = False
            if not inside and depth == 2 and title == _ENTRY_POINTS:
                inside = True
                continue
        if inside:
            numbers.add(number)
    return numbers


def _is_history_row(line: str) -> bool:
    if not line.lstrip().startswith("|"):
        return False
    cells = split_cells(line)
    return bool(cells) and cells[0].startswith("History question")


def _normalise(source_rel: str, file_part: str) -> str | None:
    base = source_rel.rsplit("/", 1)[0] if "/" in source_rel else "."
    rel = posixpath.normpath(posixpath.join(base, file_part))
    if rel == ".." or rel.startswith("../"):
        return None
    return rel


def _under(rel: str, base: str) -> bool:
    return rel == base or rel.startswith(base + "/")


def _tracked(rel: str, tracked: set[str]) -> bool:
    """Whether a resolved target has a tracked file behind it.

    A directory target counts when a tracked file sits below it. An untracked
    or gitignored target counts as missing, so an archived link's outcome does
    not depend on what the local working tree happens to contain.
    """
    if rel in tracked:
        return True
    prefix = rel.rstrip("/") + "/"
    return any(path.startswith(prefix) for path in tracked)


def _covered(rel: str, paths: list[str]) -> bool:
    """Whether `rel` equals an entry or sits below a directory-prefix entry."""
    for prefix in paths:
        if prefix.endswith("/"):
            if rel.startswith(prefix):
                return True
        elif rel == prefix:
            return True
    return False


def _read_text(path: Path) -> str | None:
    try:
        text = path.read_text(encoding="utf-8-sig", errors="replace")
    except OSError:
        return None
    return None if "\0" in text else text
