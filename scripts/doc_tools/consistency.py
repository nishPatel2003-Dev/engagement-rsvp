"""Backlog, brief-sync, section, stray and log-row checks.

All read-only over the corpus; the backlog legend owns Status and Timing
values, the active brief owns what is pulled, the active log owns the
record of a cited follow-up.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

from doc_tools.backlog import parse_backlog, split_cells
from doc_tools.budgets import (
    active_sprint,
    active_sprint_dir,
    brief_status,
    is_draft_status,
)
from doc_tools.config import load, layout
from doc_tools.findings import Finding

_STATUSES = {"Open", "Pulled", "Deferred", "Unresolved"}
_ROW_GUIDE = 600
_SECTION_SPRINT_GOAL = 1500
_SECTION_DAY_CARD = 2000
_SECTION_LOG_INDEX = 3000
_LOG_ROW_GUIDE = 1500
_BID = re.compile(r"\bB-\d+\b")
_LOG_ROW = re.compile(r"^\|\s*(\d{4}-\d{2}-\d{2})\s*\|")
_HEADING_SPRINT_GOAL = re.compile(r"^##\s+Sprint Goal\b")
_HEADING_DAY_GOAL_MAP = re.compile(r"^##\s+Day Goal Map\b")
_HEADING_DAY_CARD = re.compile(r"^##\s+Day Card\b")
_HEADING_DECISIONS_INDEX = re.compile(r"^##\s+Decisions index\b")


def _read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def _section(text: str, heading: re.Pattern[str]) -> str | None:
    """Raw text from the matching heading to the next H2, or None."""
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if heading.match(line.strip()):
            body = [line]
            for under in lines[i + 1:]:
                if under.lstrip().startswith("## "):
                    break
                body.append(under)
            return "\n".join(body)
    return None


def check_backlog(root: Path) -> list[Finding]:
    """Status legend, Pulled agreement, Related existence; long rows as a count."""
    backlog_rel = layout(root).backlog
    path = root / backlog_rel
    if not path.is_file():
        return [Finding("INFO", backlog_rel, "backlog absent; consistency skipped")]
    text = _read(path)
    rows = parse_backlog(text)
    known = {r.id for r in rows}
    findings: list[Finding] = []
    for n, line in enumerate(text.splitlines(), start=1):
        if line.startswith("| B-"):
            cells = split_cells(line)
            if len(cells) != 10:
                findings.append(Finding(
                    "FAIL", backlog_rel,
                    f"line {n}: {cells[0] if cells else '?'}: row has {len(cells)}"
                    " cells (10 expected)"))
    for row in rows:
        if row.status not in _STATUSES:
            findings.append(Finding(
                "FAIL", backlog_rel,
                f"{row.id}: Status '{row.status}' is outside Open|Pulled|Deferred|Unresolved"))
        if (row.status == "Pulled") != bool(row.pulled_into):
            findings.append(Finding(
                "FAIL", backlog_rel,
                f"{row.id}: Status 'Pulled' and Pulled into '{row.pulled_into or '-'}' disagree"))
        for related in row.related:
            if related not in known:
                findings.append(Finding(
                    "FAIL", backlog_rel,
                    f"{row.id}: Related {related} is absent from the backlog"))
    long_rows = sum(
        1 for line in text.splitlines()
        if line.startswith("| B-") and len(line.encode("utf-8")) > _ROW_GUIDE
    )
    if long_rows:
        findings.append(Finding(
            "INFO", backlog_rel,
            f"{long_rows} backlog rows exceed the {_ROW_GUIDE}-byte row guide (count only)"))
    return findings


def check_brief_sync(root: Path) -> list[Finding]:
    """Every row Pulled into the active sprint must be named in its brief."""
    sprint_dir = active_sprint_dir(root)
    n = active_sprint(root)
    if sprint_dir is None or n is None:
        return [Finding("INFO", "docs", "no active sprint; brief sync skipped")]
    brief = sprint_dir / f"{sprint_dir.name}_brief.md"
    brief_text = _read(brief)
    backlog_path = root / layout(root).backlog
    rows = parse_backlog(_read(backlog_path)) if backlog_path.is_file() else []
    findings: list[Finding] = []
    for row in rows:
        if row.status != "Pulled" or not row.pulled_into:
            continue
        digits = re.search(r"\d+", row.pulled_into)
        if digits and int(digits.group()) == n and row.id not in brief_text:
            findings.append(Finding(
                "WARN", brief.relative_to(root).as_posix(),
                f"{row.id} is Pulled into sprint{n} but is not named in its brief"))
    return findings


def check_sections(root: Path) -> list[Finding]:
    """## Day Goal Map presence and ## Sprint Goal (active brief), ## Day Card (active plans) and the active
    log's ## Decisions index size caps."""
    sprint_dir = active_sprint_dir(root)
    n = active_sprint(root)
    if sprint_dir is None or n is None:
        return [Finding("INFO", "docs", "no active sprint; sections skipped")]
    findings: list[Finding] = []
    brief = sprint_dir / f"{sprint_dir.name}_brief.md"
    brief_rel = brief.relative_to(root).as_posix()
    brief_text = _read(brief)
    if _section(brief_text, _HEADING_DAY_GOAL_MAP) is None:
        draft = is_draft_status(brief_status(brief))
        findings.append(Finding(
            "INFO" if draft else "WARN", brief_rel,
            "active brief has no ## Day Goal Map section"))
    goal = _section(brief_text, _HEADING_SPRINT_GOAL)
    if goal is None:
        findings.append(Finding(
            "INFO", brief_rel,
            f"active brief has no ## Sprint Goal section (the ≤{_SECTION_SPRINT_GOAL}-byte cap applies once it does)"))
    elif len(goal.encode("utf-8")) > _SECTION_SPRINT_GOAL:
        findings.append(Finding(
            "WARN", brief_rel,
            f"## Sprint Goal is {len(goal.encode('utf-8'))} bytes (guide ≤{_SECTION_SPRINT_GOAL})"))
    days = sprint_dir / "days"
    if days.is_dir():
        for plan in sorted(days.glob("day*_plan.md")):
            card = _section(_read(plan), _HEADING_DAY_CARD)
            if card is not None and len(card.encode("utf-8")) > _SECTION_DAY_CARD:
                findings.append(Finding(
                    "WARN", plan.relative_to(root).as_posix(),
                    f"## Day Card is {len(card.encode('utf-8'))} bytes (guide ≤{_SECTION_DAY_CARD})"))
    log = sprint_dir / f"{sprint_dir.name}_log.md"
    index = _section(_read(log), _HEADING_DECISIONS_INDEX) if log.is_file() else None
    if log.is_file() and index is None:
        findings.append(Finding(
            "INFO", log.relative_to(root).as_posix(),
            f"active log has no ## Decisions index section (the ≤{_SECTION_LOG_INDEX}-byte cap applies once it does)"))
    if index is not None and len(index.encode("utf-8")) > _SECTION_LOG_INDEX:
        findings.append(Finding(
            "WARN", log.relative_to(root).as_posix(),
            f"## Decisions index is {len(index.encode('utf-8'))} bytes "
            f"(guide ≤{_SECTION_LOG_INDEX}); move resolved rows to the owning log or doc"))
    return findings


def check_strays(root: Path) -> list[Finding]:
    """B-IDs cited in the active sprint's brief or days must exist somewhere."""
    sprint_dir = active_sprint_dir(root)
    n = active_sprint(root)
    if sprint_dir is None or n is None:
        return [Finding("INFO", "docs", "no active sprint; strays skipped")]
    backlog_path = root / layout(root).backlog
    known = ({r.id for r in parse_backlog(_read(backlog_path))}
             if backlog_path.is_file() else set())
    sprint_rel = sprint_dir.relative_to(root).as_posix()
    texts = []
    brief_text = _read(sprint_dir / f"{sprint_dir.name}_brief.md")
    if brief_text:
        texts.append(brief_text)
    days = sprint_dir / "days"
    if days.is_dir():
        for day_file in sorted(days.glob("day*.md")):
            day_text = _read(day_file)
            if day_text:
                texts.append(day_text)
    log_text = _read(sprint_dir / f"{sprint_dir.name}_log.md")
    cited = sorted({bid for text in texts for bid in _BID.findall(text)})
    findings: list[Finding] = []
    for bid in cited:
        if bid not in known and bid not in log_text:
            findings.append(Finding(
                "WARN", sprint_rel,
                f"{bid} is cited in the active sprint files but is absent from the "
                f"backlog and not named in the active log"))
    return findings


_PLAN_STATUS = re.compile(r"^>\s*Status:\s*(.+)")
_HEADING_DAY_OBJECTIVE = re.compile(r"^##\s+Day-Objective Manual Check\b")
_HEADING_REGRESSION = re.compile(r"^##\s+Regression Coverage\b")
_HEADING_DAILY_FILE_MAP = re.compile(r"^##\s+Daily File Map\b")
_MANUAL_CHECK_LABELS = (
    "Outcome to demonstrate:", "Mode:", "Starting state:",
    "Interactions:", "Assertions:", "Evidence:", "Journeys:",
)
_JOURNEYS_FIELD = re.compile(r"^Journeys:\s*(.*?)\s*$")
_JOURNEY_NONE = re.compile(
    r"^none\s*(?:[\u2014\u2013-]\s*|\s+)\S.*$", re.IGNORECASE)
_JOURNEY_NONE_PREFIX = re.compile(
    r"^none(?:\s*[\u2014\u2013-]\s*|\s+|$)", re.IGNORECASE)
_JOURNEY_NONE_TRAILING_DASH = re.compile(
    r"^none\s*[\u2014\u2013-]+\s*$", re.IGNORECASE)
_PLAN_DAY = re.compile(r"^day(\d{2})_plan\.md$")
_FILE_MAP_DAY = re.compile(r"^(?:day\s*)?(\d{1,2})$", re.IGNORECASE)


def _table_separator(line: str) -> bool:
    cells = split_cells(line)
    return bool(cells) and all(
        re.fullmatch(r":?-{3,}:?", cell.strip()) for cell in cells
    )


def _regression_tables(section: str | None) -> list[tuple[int, list[list[str]]]]:
    """Return Gate step column and data rows for matching markdown tables."""
    if section is None:
        return []
    lines = section.splitlines()
    tables: list[tuple[int, list[list[str]]]] = []
    i = 0
    while i + 1 < len(lines):
        if not lines[i].strip().startswith("|") or not _table_separator(lines[i + 1]):
            i += 1
            continue
        headers = split_cells(lines[i])
        gate_column = next((
            index for index, cell in enumerate(headers)
            if cell.strip().strip("`").strip() == "Gate step"
        ), None)
        if gate_column is None:
            i += 2
            continue
        rows: list[list[str]] = []
        j = i + 2
        while j < len(lines) and lines[j].strip().startswith("|"):
            if (j + 1 < len(lines) and lines[j + 1].strip().startswith("|")
                    and _table_separator(lines[j + 1])):
                break
            if not _table_separator(lines[j]):
                rows.append(split_cells(lines[j]))
            j += 1
        tables.append((gate_column, rows))
        i = j
    return tables


def _plan_status(text: str) -> str:
    """The plan's `> Status:` value, or empty — the shared plan-state read."""
    return next((
        match.group(1).strip()
        for line in text.splitlines()
        if (match := _PLAN_STATUS.match(line))
    ), "")


def _plan_is_draft(text: str) -> bool:
    return _plan_status(text).lower().startswith("draft")


def check_plan_close_sections(root: Path) -> list[Finding]:
    """Guide draft day plans and validate cited gate battery step IDs."""
    sprint_dir = active_sprint_dir(root)
    if sprint_dir is None or active_sprint(root) is None:
        return [Finding("INFO", "docs", "no active sprint; plan close sections skipped")]

    findings: list[Finding] = []
    gate_tokens: list[tuple[str, str, str]] = []
    days = sprint_dir / "days"
    if days.is_dir():
        for plan in sorted(days.glob("day*_plan.md")):
            text = _read(plan)
            rel = plan.relative_to(root).as_posix()
            is_draft = _plan_is_draft(text)

            manual = _section(text, _HEADING_DAY_OBJECTIVE)
            if is_draft:
                # Journeys: is enforced separately by check_journey_ids (only
                # a draft's missing field warns); it is in _MANUAL_CHECK_LABELS
                # because that list names the Daily Plan Additions fields.
                missing = [
                    label for label in _MANUAL_CHECK_LABELS
                    if label != "Journeys:"
                    and (manual is None or label not in manual)
                ]
                if missing:
                    findings.append(Finding(
                        "WARN", rel,
                        "draft plan: ## Day-Objective Manual Check lacks "
                        f"{', '.join(missing)} (templates Daily Plan Additions)"
                    ))

            tables = _regression_tables(_section(text, _HEADING_REGRESSION))
            if is_draft and not tables:
                findings.append(Finding(
                    "WARN", rel,
                    "draft plan has no ## Regression Coverage table with a Gate step "
                    "column (templates Daily Plan Additions)"
                ))
            for gate_column, rows in tables:
                for cells in rows:
                    first_cell = cells[0].strip() if cells else ""
                    gate_cell = cells[gate_column] if len(cells) > gate_column else ""
                    for raw_token in gate_cell.split(","):
                        token = raw_token.replace("`", "").strip()
                        if token:
                            gate_tokens.append((rel, first_cell, token))

    gate_ids: set[str] | None = None
    if gate_tokens:
        gate_ids = _gate_step_ids(root)
        if gate_ids is None:
            findings.append(Finding(
                "INFO", "scripts/gate.py",
                "could not load the gate's step ids; Gate step validation skipped"
            ))

    if gate_ids is not None:
        for rel, first_cell, token in gate_tokens:
            if token not in gate_ids:
                findings.append(Finding(
                    "WARN", rel,
                    f"Regression Coverage row '{first_cell}': gate step '{token}' "
                    "is not a scripts/gate step"
                ))
    return findings


def _gate_step_ids(root: Path) -> set[str] | None:
    """Step ids the gate knows: `gate.step_ids(root)` or `gate.BATTERY_IDS`
    when the gate module imports, plus the configured `[gate.steps]` names;
    None when the gate cannot be read at all."""
    import importlib.util

    configured = {
        str(step.get("name")) for step in load(root)["gate"]["steps"]
        if isinstance(step, dict) and step.get("name")
    }
    gate_path = root / "scripts" / "gate.py"
    if not gate_path.is_file():
        return configured or None
    try:
        spec = importlib.util.spec_from_file_location("_doc_check_gate", gate_path)
        if spec is None or spec.loader is None:
            return configured or None
        module = importlib.util.module_from_spec(spec)
        # Registered first: dataclasses and typing resolve a class's module
        # through sys.modules while the gate executes.
        previous = sys.modules.get(spec.name)
        sys.modules[spec.name] = module
        try:
            spec.loader.exec_module(module)
        finally:
            if previous is None:
                sys.modules.pop(spec.name, None)
            else:
                sys.modules[spec.name] = previous
    except Exception:  # an unimportable gate is reported as a skip, never a pass
        return configured or None
    if callable(getattr(module, "step_ids", None)):
        ids = module.step_ids(root)
    else:
        ids = getattr(module, "BATTERY_IDS", ())
    return configured | {str(i) for i in ids}


def _daily_file_map_starts_closed(brief_text: str, day: str) -> bool:
    """True when the active brief's Daily File Map row for `day` — the cell
    after Day, Design and Plan — starts `Closed`.

    Day cells are `DD` in the live brief and may be `D`/`day DD`; the outcome
    cell is read with `split_cells`, so a `Closed` inside a link or another
    column never counts.
    """
    section = _section(brief_text, _HEADING_DAILY_FILE_MAP)
    if section is None:
        return False
    wanted = str(int(day))
    for line in section.splitlines():
        if not line.strip().startswith("|"):
            continue
        cells = split_cells(line)
        if len(cells) < 4:
            continue
        match = _FILE_MAP_DAY.match(cells[0].strip())
        if match and str(int(match.group(1))) == wanted:
            return cells[3].lstrip().startswith("Closed")
    return False


def _journeys_field(manual: str | None) -> str | None:
    """The `Journeys:` value inside ## Day-Objective Manual Check, or None.

    The field is expected in that section by the Daily Plan Additions; a
    same-named line in another section is not the plan's field.
    """
    if manual is None:
        return None
    for line in manual.splitlines():
        match = _JOURNEYS_FIELD.match(line.strip())
        if match:
            return match.group(1).strip()
    return None


def _journey_ids(value: str) -> list[str]:
    """Comma-separated journey ids (whitespace around entries trimmed).

    `none — <reason>` is the accepted no-journey form and yields no ids.
    """
    if _JOURNEY_NONE.match(value.strip()):
        return []
    return [token.strip() for token in value.split(",") if token.strip()]


def _journey_value_problem(value: str) -> str | None:
    """The empty/`none`-without-reason defect in a present field, or None.

    A blank or comma-only value carries no journey id and no UI-free reason,
    so treating it as an empty id list would let the required field pass
    without the declaration its owner contract requires.
    """
    stripped = value.strip()
    if _JOURNEY_NONE_TRAILING_DASH.match(stripped):
        return "declares `none` without a reason"
    if _JOURNEY_NONE.match(stripped):
        return None
    if _JOURNEY_NONE_PREFIX.match(stripped):
        return "declares `none` without a reason"
    if not any(token.strip() for token in stripped.split(",")):
        return "is empty (name journey ids or `none — <reason>`)"
    return None


def check_journey_ids(root: Path) -> list[Finding]:
    """Draft plans carry `Journeys:`; a Closed day's ids exist in the pack.

    Existing plans without the field are left alone: only a draft is warned,
    and only a day whose active-brief file-map row starts `Closed` fails for
    an unknown id. A quarantined journey is a file in the pack, so it counts
    as existing. The pack dir is `[doc_check] journeys_dir`; when unset, ids
    are not resolved (only the field's shape is judged).
    """
    sprint_dir = active_sprint_dir(root)
    if sprint_dir is None or active_sprint(root) is None:
        return [Finding("INFO", "docs", "no active sprint; journey ids skipped")]
    days = sprint_dir / "days"
    if not days.is_dir():
        return []
    brief = sprint_dir / f"{sprint_dir.name}_brief.md"
    brief_text = _read(brief)
    journeys_rel = str(load(root)["doc_check"].get("journeys_dir", "")).strip("/")
    known = {
        path.stem for path in (root / journeys_rel).glob("*.json") if path.is_file()
    } if journeys_rel else set()
    findings: list[Finding] = []
    for plan in sorted(days.glob("day*_plan.md")):
        match = _PLAN_DAY.match(plan.name)
        if match is None:
            continue
        day = match.group(1)
        text = _read(plan)
        rel = plan.relative_to(root).as_posix()
        value = _journeys_field(_section(text, _HEADING_DAY_OBJECTIVE))
        if value is None:
            if _plan_is_draft(text):
                findings.append(Finding(
                    "WARN", rel,
                    "draft plan: ## Day-Objective Manual Check lacks Journeys: "
                    "(name the journey ids the day's walk records, or "
                    "`none — <reason>` when no goal is UI-observable)"
                ))
            continue
        closed = _daily_file_map_starts_closed(brief_text, day)
        problem = _journey_value_problem(value)
        if problem is not None:
            is_draft = _plan_is_draft(text)
            level = "FAIL" if closed else ("WARN" if is_draft else "INFO")
            prefix = "draft plan: " if is_draft and not closed else f"day{day}: "
            findings.append(Finding(
                level, rel, f"{prefix}Journeys: {problem}"))
            continue
        if not closed or not journeys_rel:
            continue
        for journey_id in _journey_ids(value):
            if journey_id not in known:
                findings.append(Finding(
                    "FAIL", rel,
                    f"day{day}: Journeys: id '{journey_id}' is absent from "
                    f"{journeys_rel} (the day is Closed in "
                    f"{brief.relative_to(root).as_posix()}'s Daily File Map)"
                ))
    return findings


def check_log_rows(root: Path) -> list[Finding]:
    """Oversized dated log rows, at most five listed."""
    sprint_dir = active_sprint_dir(root)
    if active_sprint(root) is None:
        return [Finding("INFO", "docs", "no active sprint; log rows skipped")]
    log = sprint_dir / f"{sprint_dir.name}_log.md"
    if not log.is_file():
        return []
    log_rel = log.relative_to(root).as_posix()
    oversized: list[tuple[str, int]] = []
    for line in _read(log).splitlines():
        m = _LOG_ROW.match(line)
        if not m:
            continue
        size = len(line.encode("utf-8"))
        if size > _LOG_ROW_GUIDE:
            oversized.append((m.group(1), size))
    findings = [
        Finding("INFO", log_rel, f"active-log row dated {d} is {s} bytes (guide ≤{_LOG_ROW_GUIDE})")
        for d, s in oversized[:5]
    ]
    if len(oversized) > 5:
        findings.append(Finding(
            "INFO", log_rel, f"(+{len(oversized) - 5} more oversized log rows)"))
    return findings
