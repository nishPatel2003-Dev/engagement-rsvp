"""Parse and render compact views of docs/process/backlog.md.

Read-only helpers: one-line-per-row scan lines for planning and grooming,
full blocks per B-ID for pulling the exact cells. The backlog owns the
column legend; this module only reads it.
"""

from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class BacklogRow:
    """One `| B-...` row of docs/process/backlog.md."""

    id: str
    item: str
    type: str
    status: str
    pulled_into: str
    related: tuple[str, ...]
    priority: str
    size: str
    timing: str
    source: str
    story: str = ""


_STORY_RE = re.compile(r"^## (US-\d+)\b")
_EPIC_RE = re.compile(r"^## (E-\d+)\b")
_STORY_BULLET_RE = re.compile(r"^\s*-\s+\*\*(US-\d+)\b")
_STORY_PREFIX_RE = re.compile(r"^\s*(US-\d+)\s*:")

# Row columns exempt from checks that judge current prose: the pull target,
# the timing and the source/owner cell.
PULLED_INTO_COLUMN = 4
TIMING_COLUMN = 8
SOURCE_COLUMN = 9


def cell_spans(line: str) -> list[tuple[int, int]]:
    """Start and end offsets of each cell in a markdown table row.

    Splits on each `|` that is not escaped and not inside a backtick span,
    drops an empty first and last border cell, and trims surrounding whitespace
    from each remaining span. `split_cells` and the history-marker source
    column both read these spans, so their cell boundaries cannot drift.
    """
    raw: list[tuple[int, int]] = []
    start = 0
    in_code = False
    prev = ""
    for index, ch in enumerate(line):
        if ch == "|" and not in_code and prev != "\\":
            raw.append((start, index))
            start = index + 1
        elif ch == "`":
            in_code = not in_code
        prev = ch
    raw.append((start, len(line)))
    if raw and line[raw[0][0]:raw[0][1]] == "":
        raw.pop(0)
    if raw and line[raw[-1][0]:raw[-1][1]] == "":
        raw.pop()
    spans: list[tuple[int, int]] = []
    for left, right in raw:
        segment = line[left:right]
        lead = len(segment) - len(segment.lstrip())
        spans.append((left + lead, left + len(segment.rstrip())))
    return spans


def split_cells(line: str) -> list[str]:
    """Split a markdown table row, keeping `\\|` and pipes inside backticks.

    Returns `cell_spans` text: each cell without its border pipes or outer
    whitespace.
    """
    return [line[left:right] for left, right in cell_spans(line)]


def parse_backlog(text: str) -> list[BacklogRow]:
    """Lines starting `| B-` become rows.

    Under a `## US-NN` heading the heading owns the story. Epic sections
    (`## E-NN`) carry their stories as bullets, so a row's own `US-NN:` item
    prefix wins; an unprefixed row uses the section's single story bullet, and
    an ambiguous unprefixed row under several bullets stays unattributed
    rather than inheriting the previous US heading.
    """
    rows: list[BacklogRow] = []
    story = ""
    epic_section = False
    section_stories: list[str] = []
    for line in text.splitlines():
        story_match = _STORY_RE.match(line)
        if story_match:
            story = story_match.group(1)
            epic_section = False
            section_stories = []
            continue
        if _EPIC_RE.match(line):
            story = ""
            epic_section = True
            section_stories = []
            continue
        bullet_match = _STORY_BULLET_RE.match(line)
        if bullet_match:
            section_stories.append(bullet_match.group(1))
            continue
        if not line.startswith("| B-"):
            continue
        cells = split_cells(line)
        if len(cells) < 10:
            continue
        prefix_match = _STORY_PREFIX_RE.match(cells[1])
        if prefix_match:
            row_story = prefix_match.group(1)
        elif epic_section:
            row_story = section_stories[0] if len(section_stories) == 1 else ""
        else:
            row_story = story
        rows.append(
            BacklogRow(
                id=cells[0],
                item=cells[1],
                type=cells[2],
                status=cells[3],
                pulled_into=cells[4],
                related=tuple(part.strip() for part in cells[5].split(",") if part.strip()),
                priority=cells[6],
                size=cells[7],
                timing=cells[8],
                source=cells[9],
                story=row_story,
            )
        )
    return rows


def short_title(item: str, limit: int = 60) -> str:
    """First sentence, capped at `limit` characters ending `...`."""
    sentence_end = item.find(". ")
    title = item[:sentence_end] if sentence_end != -1 else item
    title = title.strip()
    if len(title) > limit:
        title = title[: limit - 3].rstrip() + "..."
    return title


def _related(rel: tuple[str, ...]) -> str:
    return ",".join(rel) if rel else "-"


SCAN_LINE_LIMIT = 160


def _scan_line(row: BacklogRow) -> str:
    """Scan line, related list trimmed with `(+N)` when the line exceeds the cap.

    Fixed fields and the title are always kept; the full related list is
    available through --full. One line per row never becomes two.
    """
    prefix = (
        f"{row.id} | {row.status} | {row.priority} | {row.timing}"
        f" | {row.story or '-'} | "
    )
    title = short_title(row.item)
    line = f"{prefix}{_related(row.related)} | {title}"
    if len(line.encode("utf-8")) <= SCAN_LINE_LIMIT:
        return line
    for keep in range(len(row.related), -1, -1):
        rest = len(row.related) - keep
        shown = f"{','.join(row.related[:keep])} (+{rest})" if keep else f"- (+{rest})"
        line = f"{prefix}{shown} | {title}"
        if len(line.encode("utf-8")) <= SCAN_LINE_LIMIT:
            return line
    return f"{prefix}- | " + title


def format_scan(
    rows: list[BacklogRow],
    status: str | None = None,
    ids: tuple[str, ...] = (),
) -> str:
    """One line per row: `ID | Status | Priority | Timing | Story | Related | title`."""
    lines = []
    for row in rows:
        if status is not None and row.status != status:
            continue
        if ids and row.id not in ids:
            continue
        lines.append(_scan_line(row))
    return "\n".join(lines)


def format_full(rows: list[BacklogRow], ids: tuple[str, ...] = ()) -> str:
    """Every cell of the selected rows, one three-line block each."""
    blocks = []
    for row in rows:
        if ids and row.id not in ids:
            continue
        blocks.append(
            f"{row.id} [story {row.story or '-'}] type={row.type or '-'}"
            f" status={row.status} pulled_into={row.pulled_into or '-'}"
            f" related={_related(row.related)} priority={row.priority}"
            f" size={row.size} timing={row.timing or '-'}\n"
            f"  {row.item}\n"
            f"  source: {row.source or '-'}"
        )
    return "\n".join(blocks)
