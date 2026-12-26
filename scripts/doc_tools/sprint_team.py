"""Sprint Team capacity block in the active brief.

Capacity is the active brief's `## Sprint Team` table:
`| Contributor | GitHub | Role | Day N ... |` (one column per sprint day), one row per
contributor taking part, each day cell that day's hours (0 = off). A non-Draft
active brief must carry the block with at least one row; every GitHub handle
must be in the `[[team.contributors]]` pool of `factory.toml` and every hour
cell numeric and non-negative. A Draft brief (`Draft — awaiting team
planning`) is valid while unfilled: its gaps are INFO, its filled rows are
still validated. A day-column count different from `team.sprint_days` WARNs.
"""

from __future__ import annotations

import re
from pathlib import Path

from doc_tools.backlog import split_cells
from doc_tools.budgets import active_sprint_dir, brief_status, is_draft_status
from doc_tools.config import contributors, load
from doc_tools.findings import Finding
from doc_tools.ratchet import level

CHECK = "sprint_team"
HEADING = "Sprint Team"
_HEADING = re.compile(r"^##\s+Sprint Team\s*$")
# The Sprint Team header row; its `Day N` cells are a column schema, so
# sprint_refs exempts exactly this row (shared so the two checks agree).
HEADER_ROW = re.compile(
    r"^\s*\|\s*Contributor\s*\|\s*GitHub\s*\|\s*Role\s*\|"
    r"(?:\s*Day\s*\d+\s*\|)*(?:\s*(?:\.\.\.|…)\s*\|)?\s*$")
_SEPARATOR = re.compile(r"^\|[\s:|-]*-[\s:|-]*\|?\s*$")
_DAY = re.compile(r"^Day\s*(\d+)$", re.IGNORECASE)
_PLACEHOLDER = re.compile(r"^(?:<[^>]*>|TODO\b.*|-|)$")
_HOURS = re.compile(r"^\d+(?:\.\d+)?$")
_FIXED = ("Contributor", "GitHub", "Role")


def _table(text: str) -> tuple[list[str], list[list[str]]] | None:
    """(header, rows) of the first table under `## Sprint Team`; None when absent."""
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if not _HEADING.match(line.strip()):
            continue
        header: list[str] | None = None
        rows: list[list[str]] = []
        for under in lines[i + 1:]:
            stripped = under.strip()
            if stripped.startswith("## "):
                break
            if not stripped.startswith("|"):
                if header is not None and stripped:
                    break
                continue
            if _SEPARATOR.match(stripped):
                continue
            cells = [c.strip() for c in split_cells(stripped)]
            if header is None:
                header = cells
            else:
                rows.append(cells)
        return (header or [], rows)
    return None


def _handle(cell: str) -> str:
    return cell.strip().strip("`").lstrip("@").strip()


def check_sprint_team(root: Path) -> list[Finding]:
    sprint_dir = active_sprint_dir(root)
    if sprint_dir is None:
        return [Finding("INFO", "docs", "no active sprint; sprint team skipped")]
    brief = sprint_dir / f"{sprint_dir.name}_brief.md"
    rel = brief.relative_to(root).as_posix()
    draft = is_draft_status(brief_status(brief))
    gap = "INFO" if draft else level(CHECK)
    text = brief.read_text(encoding="utf-8", errors="replace")
    table = _table(text)
    if table is None:
        return [Finding(gap, rel, f"no ## {HEADING} block (capacity is recorded there)")]
    header, rows = table
    if [h.strip() for h in header[:3]] != list(_FIXED):
        return [Finding(
            gap, rel,
            f"## {HEADING} table must start | Contributor | GitHub | Role | then one 'Day N' column per day")]
    findings: list[Finding] = []
    day_cols = header[3:]
    bad_days = [h for h in day_cols if not _DAY.match(h.strip())]
    if bad_days:
        findings.append(Finding(
            level(CHECK), rel, f"## {HEADING} day columns must read 'Day N': {', '.join(bad_days)}"))
    sprint_days = load(root)["team"]["sprint_days"]
    if day_cols and len(day_cols) != sprint_days:
        findings.append(Finding(
            "WARN", rel,
            f"## {HEADING} has {len(day_cols)} day columns; team.sprint_days is {sprint_days}"))
    pool = {_handle(str(c.get("github", ""))).lower() for c in contributors(root)}
    filled = 0
    for n, cells in enumerate(rows, start=1):
        handle = _handle(cells[1]) if len(cells) > 1 else ""
        if _PLACEHOLDER.match(handle) and _PLACEHOLDER.match(cells[0] if cells else ""):
            findings.append(Finding(gap, rel, f"## {HEADING} row {n} is an unfilled placeholder"))
            continue
        filled += 1
        if len(cells) != len(header):
            findings.append(Finding(
                level(CHECK), rel,
                f"## {HEADING} row {n} has {len(cells)} cells ({len(header)} expected)"))
        if handle.lower() not in pool:
            findings.append(Finding(
                level(CHECK), rel,
                f"## {HEADING} row {n}: GitHub handle '{handle}' is not in the "
                "[[team.contributors]] pool of factory.toml"))
        for col, cell in zip(day_cols, cells[3:]):
            if not _HOURS.match(cell.strip()):
                findings.append(Finding(
                    level(CHECK), rel,
                    f"## {HEADING} row {n} ({handle}) {col}: hours '{cell}' is not a "
                    "non-negative number"))
    if filled == 0:
        findings.append(Finding(gap, rel, f"## {HEADING} names no contributor yet"))
    return findings
