"""Navigation check: bytes an agent must load whole per routing-table row.

Tier 0 is bounded by the AGENTS.md budget and the section caps; this check
bounds Tier 1. It reads the AGENTS.md reading matrix and the workflow's
Bounded Context table, takes each row's mandatory column (the second), and
sums the files it names without an anchor: an anchored link is a bounded
section read, a whole-file mention is not. Expand-only columns are ignored.
"""

from __future__ import annotations

import re
from pathlib import Path

from doc_tools.budgets import NAV_ROW_GUIDE, lf_size
from doc_tools.config import layout
from doc_tools.findings import Finding
from doc_tools.links import resolve_target

def routing_tables(root: Path) -> tuple[tuple[str, str, bool], ...]:
    return (
        ("AGENTS.md", "Reading matrix", True),
        (layout(root).sprint_workflow, "Bounded Context", False),
    )

_HEADING = re.compile(r"^(#{1,6})\s+(.+?)\s*$")
_SEPARATOR = re.compile(r"^\|[\s:|-]+\|?\s*$")
_LINK = re.compile(r"\[([^\]]*)\]\(([^)\s]+)[^)]*\)")
_BARE_PATH = re.compile(r"(?<![\w/.-])([\w.-]+(?:/[\w.-]+)*\.md)(?![\w/-])")
_PLACEHOLDER = re.compile(r"[<>*]|NN|DD")


def _table_rows(text: str, heading: str) -> list[list[str]] | None:
    """Cells of the first table under `heading`; None when heading or table is absent."""
    lines = text.splitlines()
    start = level = None
    for i, line in enumerate(lines):
        m = _HEADING.match(line)
        if m and m.group(2).strip() == heading:
            start, level = i + 1, len(m.group(1))
            break
    if start is None:
        return None
    rows: list[list[str]] = []
    in_table = False
    for line in lines[start:]:
        m = _HEADING.match(line)
        if m and len(m.group(1)) <= level:
            break
        stripped = line.strip()
        if stripped.startswith("|"):
            in_table = True
            if not _SEPARATOR.match(stripped):
                rows.append([c.strip() for c in stripped.strip("|").split("|")])
        elif in_table:
            break
    return rows[1:] if rows else None


def _resolve_bare(root: Path, token: str) -> str | None:
    for cand in (token, f"{layout(root).docs}/{token}"):
        if (root / cand).is_file():
            return cand
    return None


def _cell_reads(root: Path, table_rel: str, cell: str) -> list[str]:
    reads: list[str] = []

    def add(rel: str | None) -> None:
        if rel and rel != table_rel and rel not in reads and (root / rel).is_file():
            reads.append(rel)

    for m in _LINK.finditer(cell):
        target = m.group(2).strip("<>")
        if "#" in target or re.match(r"^(https?|mailto):", target, re.IGNORECASE):
            continue
        add(resolve_target(root, table_rel, target))
    for m in _BARE_PATH.finditer(_LINK.sub(" ", cell)):
        token = m.group(1)
        if not _PLACEHOLDER.search(token):
            add(_resolve_bare(root, token))
    return reads


def mandatory_reads(root: Path, table_rel: str, heading: str) -> list[tuple[str, list[str]]] | None:
    """(row label, whole-file mandatory reads) per routing row; None when the table is absent."""
    path = root / table_rel
    if not path.is_file():
        return None
    rows = _table_rows(path.read_text(encoding="utf-8", errors="replace"), heading)
    if rows is None:
        return None
    return [(cells[0], _cell_reads(root, table_rel, cells[1]))
            for cells in rows if len(cells) >= 2]


def check_navigation(root: Path) -> list[Finding]:
    """WARN per routing row whose whole-file mandatory reads exceed NAV_ROW_GUIDE."""
    findings: list[Finding] = []
    for table_rel, heading, required in routing_tables(root):
        if not (root / table_rel).is_file():
            findings.append(Finding("INFO", table_rel, "absent; navigation check skipped"))
            continue
        rows = mandatory_reads(root, table_rel, heading)
        if rows is None:
            level = "FAIL" if required else "WARN"
            findings.append(Finding(level, table_rel, f"no routing table under ## {heading}"))
            continue
        for label, reads in rows:
            sizes = [(rel, lf_size(root / rel)) for rel in reads]
            total = sum(size for _rel, size in sizes)
            if total > NAV_ROW_GUIDE:
                listed = ", ".join(f"{rel} ({size})" for rel, size in sizes)
                findings.append(Finding(
                    "WARN", table_rel,
                    f"row '{label}': {total} bytes of whole-file mandatory reads "
                    f"(guide ≤{NAV_ROW_GUIDE}): {listed}; link a section anchor "
                    f"or move the file to the expand column"))
    return findings
