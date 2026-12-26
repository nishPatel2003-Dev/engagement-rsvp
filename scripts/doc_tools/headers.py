"""Ownership headers on current docs and the README entry-points section.

`check_ownership_headers` requires an `Owns:` and a `Read when:` line within
the first 10 lines of every current doc under the layout's docs dir and of
the root `DATA_SAFETY.md` when the data-safety module ships it; a README at any level and the active sprint's day files
are exempt, and closed-sprint history is skipped as legacy. A header matches
the blockquote, bold-colon and plain forms the corpus uses, case-insensitively.

`check_entry_points` requires the root README to carry a `## Documentation
entry points` section whose links reach every immediate subdirectory of
the docs dir except the sprint directories and the in-flight dir, plus
`AGENTS.md`, the archive index and `DATA_SAFETY.md` when present or its
module is enabled; the archive index is
required by name even before the archive exists. A link to the directory
itself or to any file inside it reaches it, resolution goes through the shared
link resolver rather than substring matches, a missing section is one finding,
and each missing target is one finding naming it; a subdirectory whose
Markdown files are all legacy (legacy baseline) reports INFO instead. An absent README reports
nothing, as the checker judges only files that exist. Read-only; findings
carry the registered severity of their own check.
"""

from __future__ import annotations

import posixpath
import re
from pathlib import Path

from doc_tools.budgets import active_sprint, is_legacy
from doc_tools.findings import Finding
from doc_tools.config import DATA_SAFETY_REL, layout
from doc_tools.layout import README_REL, current_docs
from doc_tools.links import extract_links, fence_toggle, resolve_target
from doc_tools.ratchet import level

CHECK_HEADERS = "ownership_headers"
CHECK_ENTRY_POINTS = "entry_points"

_AGENTS_REL = "AGENTS.md"

_HEADER_WINDOW = 10
_HEADERS: tuple[tuple[str, re.Pattern[str]], ...] = (
    (
        "Owns:",
        re.compile(r"^\s*(?:>\s*)?(?:\*\*)?owns:(?:\*\*)?", re.IGNORECASE),
    ),
    (
        "Read when:",
        re.compile(r"^\s*(?:>\s*)?(?:\*\*)?read\s+when:(?:\*\*)?", re.IGNORECASE),
    ),
)

_ENTRY_POINTS_TITLE = "Documentation entry points"
_HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
_SPRINT_NAME = re.compile(r"^sprint\d+$")


def check_ownership_headers(root: Path) -> list[Finding]:
    """Current docs whose first 10 lines lack `Owns:` or `Read when:`."""
    findings: list[Finding] = []
    active = active_sprint(root)
    for path in _scoped_docs(root):
        rel = path.relative_to(root).as_posix()
        if is_legacy(rel, active, root) or _is_readme(rel) or _in_active_days(root, rel, active):
            continue
        text = _read_text(path)
        if text is None:
            continue
        missing = [
            label
            for label, pattern in _HEADERS
            if not _has_header(text, pattern)
        ]
        if missing:
            findings.append(Finding(
                level(CHECK_HEADERS),
                rel,
                "missing " + ", ".join(missing)
                + f" within the first {_HEADER_WINDOW} lines",
            ))
    return findings


def check_entry_points(root: Path) -> list[Finding]:
    """README entry-points links missing for a docs/ subdir or a required file."""
    text = _read_text(root / README_REL)
    if text is None:
        return []
    section = _entry_points_section(text)
    if section is None:
        return [Finding(
            level(CHECK_ENTRY_POINTS),
            README_REL,
            f"missing '## {_ENTRY_POINTS_TITLE}' section",
        )]
    reached = _reached_targets(root, section)
    active = active_sprint(root)
    findings: list[Finding] = []
    for rel, is_dir in _required_targets(root):
        if _reaches(reached, rel):
            continue
        if is_dir and _all_legacy(root, rel, active):
            findings.append(Finding(
                "INFO", README_REL,
                f"no entry-points link reaches {rel} (every doc in it is legacy)"))
            continue
        findings.append(Finding(
            level(CHECK_ENTRY_POINTS),
            README_REL,
            f"no entry-points link reaches {rel}",
        ))
    return findings


def _all_legacy(root: Path, rel: str, active: int | None) -> bool:
    """A docs subdir holding Markdown, every file of it legacy (pre-existing)."""
    docs = [
        p.relative_to(root).as_posix() for p in sorted((root / rel).rglob("*"))
        if p.is_file() and p.suffix.lower() in (".md", ".markdown")
    ]
    return bool(docs) and all(is_legacy(doc, active, root) for doc in docs)


def _scoped_docs(root: Path) -> list[Path]:
    """Current docs under the docs dir plus the root `DATA_SAFETY.md`."""
    docs_dir = root / layout(root).docs
    scoped = {path for path in current_docs(root) if docs_dir in path.parents}
    safety = root / DATA_SAFETY_REL
    if safety.is_file():
        scoped.add(safety)
    return sorted(scoped)


def _has_header(text: str, pattern: re.Pattern[str]) -> bool:
    return any(pattern.match(line) for line in text.splitlines()[:_HEADER_WINDOW])


def _is_readme(rel: str) -> bool:
    return rel.rsplit("/", 1)[-1] == "README.md"


def _in_active_days(root: Path, rel: str, active: int | None) -> bool:
    if active is None:
        return False
    match = re.match(rf"^{re.escape(layout(root).docs)}/sprint(\d+)/days/", rel)
    return bool(match) and int(match.group(1)) == active


def _entry_points_section(text: str) -> str | None:
    """Section body under the depth-2 entry-points heading, None when absent.

    A later heading of depth two or less closes the section; deeper headings
    belong to it. Fences are tracked with the shared fence toggle, so a
    fenced heading neither opens nor closes the section, and the shared link
    extractor skips the fenced lines inside it the same way.
    """
    inside = False
    fence: str | None = None
    lines: list[str] = []
    for line in text.splitlines():
        fence = fence_toggle(fence, line)
        match = None if fence else _HEADING.match(line)
        if match:
            depth = len(match.group(1))
            if inside and depth <= 2:
                break
            if (not inside and depth == 2
                    and match.group(2).strip() == _ENTRY_POINTS_TITLE):
                inside = True
                continue
        if inside:
            lines.append(line)
    return "\n".join(lines) if inside else None


def _required_targets(root: Path) -> list[tuple[str, bool]]:
    """Rel paths the README section must reach; the flag marks a directory.

    The archive index is required by name even when it does not exist yet.
    """
    lay = layout(root)
    required: list[tuple[str, bool]] = []
    docs_dir = root / lay.docs
    in_flight_name = Path(lay.in_flight).name
    if docs_dir.is_dir():
        for path in sorted(docs_dir.iterdir()):
            if not path.is_dir():
                continue
            if _SPRINT_NAME.match(path.name) or path.name == in_flight_name:
                continue
            if path.relative_to(root).as_posix() == lay.intake:
                continue
            required.append((path.relative_to(root).as_posix(), True))
    if (root / DATA_SAFETY_REL).is_file() or lay.module_enabled("data-safety"):
        required.append((DATA_SAFETY_REL, False))
    required.append((_AGENTS_REL, False))
    required.append((lay.archive_index, False))
    return required


def _reached_targets(root: Path, section: str) -> set[str]:
    """Rel paths the section's links resolve to; unresolved links keep their
    normalised name so a by-name target still counts."""
    reached: set[str] = set()
    for _number, target in extract_links(section):
        file_part = target.partition("#")[0]
        if not file_part:
            continue
        rel = resolve_target(root, README_REL, file_part)
        if rel is None:
            rel = _normalise(file_part)
        if rel is not None:
            reached.add(rel)
    return reached


def _reaches(reached: set[str], rel: str) -> bool:
    """Whether the rel itself or something below it is reached below `rel`."""
    return any(
        item == rel or item.startswith(rel + "/")
        for item in reached
    )


def _normalise(file_part: str) -> str | None:
    rel = posixpath.normpath(posixpath.join(".", file_part))
    if rel == ".." or rel.startswith("../"):
        return None
    return rel


def _read_text(path: Path) -> str | None:
    try:
        text = path.read_text(encoding="utf-8-sig", errors="replace")
    except OSError:
        return None
    return None if "\0" in text else text
