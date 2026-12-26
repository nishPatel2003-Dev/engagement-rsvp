"""Budget table, LF sizing and active-sprint detection for the doc check.

Owns every generic budget number: a budget lives only here or in the
project's `[budgets]` overrides (path-regex -> bytes, matched first), never
in a second file. Runs read-only against the project tree.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from doc_tools import baseline
from doc_tools.config import is_vendored, layout, load, root_docs, vendored_skill_dirs
from doc_tools.findings import Finding


@dataclass(frozen=True)
class Budget:
    soft: int
    hard: int | None = None


_DEFAULT = Budget(30000)

# Whole-file mandatory reads per routing-table row (AGENTS.md reading matrix,
# workflow Bounded Context); anchored reads don't count.
NAV_ROW_GUIDE = 15000


def _rules(root: Path) -> list[tuple[re.Pattern[str], Budget]]:
    """Project overrides from `[budgets]` first, then the generic defaults."""
    lay = layout(root)
    docs, skills = re.escape(lay.docs), re.escape(lay.skills)
    units = "|".join(re.escape(u) + "/AGENTS\\.md" for u in lay.unit_paths)
    unit_readmes = "|".join(re.escape(u) + "/README\\.md" for u in lay.unit_paths)
    rules: list[tuple[re.Pattern[str], Budget]] = [
        (re.compile(pattern), Budget(size))
        for pattern, size in load(root)["budgets"].items()
    ]
    rules += [
        (re.compile(r"^(AGENTS\.md" + (f"|{units}" if units else "") + r")$"), Budget(11000, 11500)),
        (re.compile(rf"^{docs}/sprint\d+/sprint\d+_brief\.md$"), Budget(8000, 10000)),
        (re.compile(rf"^{docs}/sprint\d+/days/day\d+_design\.md$"), Budget(12000)),
        (re.compile(rf"^{docs}/sprint\d+/days/day\d+_plan\.md$"), Budget(24000)),
        (re.compile(rf"^{re.escape(lay.sprint_workflow)}$"), Budget(18000)),
        (re.compile(rf"^{re.escape(lay.backlog)}$"), Budget(185000)),
        (re.compile(rf"^{re.escape(lay.in_flight)}/specs/[^/]+\.md$"), Budget(20000)),
        (re.compile(rf"^{skills}/[^/]+/SKILL\.md$"), Budget(6000, 8000)),
        (re.compile(rf"^{skills}/[^/]+/references/[^/]+\.md$"), Budget(12000)),
        (re.compile(r"^\.opencode/skill/[^/]+/SKILL\.md$"), Budget(24000)),
        (re.compile(r"^\.opencode/agent/[^/]+\.md$"), Budget(10500, 11500)),
        (re.compile(rf"^{docs}/vision/[^/]+\.md$"), Budget(38000)),
        (re.compile(rf"^{docs}/data/data_sources\.md$"), Budget(15500, 18000)),
        (re.compile(rf"^{docs}/data/[^/]+\.md$"), Budget(30000)),
        (
            re.compile(r"^(README\.md|DATA_SAFETY\.md"
                       + (f"|{unit_readmes}" if unit_readmes else "") + r")$"),
            Budget(30000),
        ),
    ]
    return rules


def classify(rel: str, root: Path) -> Budget | None:
    """Budget for a POSIX-relative path; None when unbudgeted."""
    lay = layout(root)
    if rel == lay.archive or rel.startswith(lay.archive + "/"):
        return None
    for pattern, budget in _rules(root):
        if pattern.match(rel):
            return budget
    # Sprint-dir material nobody budgets (logs, notes, drafts) and history plans.
    if re.match(rf"^({re.escape(lay.docs)}/sprint\d+/|{re.escape(lay.in_flight)}/plans/)", rel):
        return None
    if rel.startswith(lay.docs + "/"):
        return _DEFAULT
    return None


def lf_size(path: Path) -> int:
    """Bytes with CRLF normalised to LF."""
    return len(path.read_bytes().replace(b"\r\n", b"\n"))


_UNIT_DOC_NAMES = ("README.md", "AGENTS.md")
_SKIP_DIRS = {".git", ".factory", ".gate_cache", ".venv", "node_modules", ".next", "__pycache__", ".playwright-mcp"}


def doc_files(root: Path) -> list[Path]:
    """Root policy docs, docs/skills/.opencode trees, and unit README/AGENTS docs."""
    lay = layout(root)
    vendored = vendored_skill_dirs(root)
    found: set[Path] = set()
    for name in root_docs(root):
        p = root / name
        if p.is_file():
            found.add(p)
    for unit in lay.unit_paths:
        for name in _UNIT_DOC_NAMES:
            p = root / unit / name
            if p.is_file():
                found.add(p)
    bases = {lay.docs, lay.skills.split("/", 1)[0], ".opencode"}
    for base in sorted(bases):
        b = root / base
        if not b.is_dir():
            continue
        for p in b.rglob("*.md"):
            if {part.lower() for part in p.relative_to(root).parts} & _SKIP_DIRS:
                continue
            if (root / lay.intake) in p.parents:
                continue
            if is_vendored(p.relative_to(root).as_posix(), vendored):
                continue
            found.add(p)
    return sorted(found)


_SPRINT_DIR = re.compile(r"^sprint(\d+)$")
_BRIEF_STATUS = re.compile(r"^>?\s*\*\*Status:\*\*\s*(.*)$", re.IGNORECASE)
_STATUS_HEADING = re.compile(r"^##\s+.*\bStatus\b")
_CLOSED_STATUS = re.compile(r"^[(\s]*closed\b", re.IGNORECASE)


def _reads_closed(text: str) -> bool:
    """A closed sprint's status starts with the marker (or `(closed ...)`)."""
    return bool(_CLOSED_STATUS.match(text.strip()))


def brief_status(brief: Path) -> str | None:
    """The brief's status text (`**Status:**` line or first line under a
    Status heading), None when the brief is absent or states none."""
    if not brief.is_file():
        return None
    lines = brief.read_text(encoding="utf-8", errors="replace").splitlines()
    for line in lines:
        m = _BRIEF_STATUS.match(line.strip())
        if m:
            return m.group(1).strip()
    for i, line in enumerate(lines):
        if _STATUS_HEADING.match(line.strip()):
            for under in lines[i + 1:]:
                if under.strip():
                    return under.strip()
    return None


def is_draft_status(status: str | None) -> bool:
    """A Draft brief (`Draft — awaiting team planning`) is valid but unfilled."""
    return bool(status) and status.lstrip("(* ").lower().startswith("draft")


def _brief_is_open(sprint_dir: Path) -> bool:
    """True when the sprint's brief exists and its status does not read closed."""
    brief = sprint_dir / f"{sprint_dir.name}_brief.md"
    if not brief.is_file():
        return False
    status = brief_status(brief)
    return status is None or not _reads_closed(status)


def active_sprint_dir(root: Path) -> Path | None:
    """Directory of the highest-numbered sprint whose brief is open, or None."""
    docs = root / layout(root).docs
    if not docs.is_dir():
        return None
    sprint_dirs = [
        p for p in docs.iterdir()
        if p.is_dir() and _SPRINT_DIR.match(p.name) and _brief_is_open(p)
    ]
    if not sprint_dirs:
        return None
    return max(sprint_dirs, key=lambda p: int(_SPRINT_DIR.match(p.name).group(1)))


def active_sprint(root: Path) -> int | None:
    """Highest sprint number whose brief exists and does not read closed."""
    sprint_dir = active_sprint_dir(root)
    if sprint_dir is None:
        return None
    return int(_SPRINT_DIR.match(sprint_dir.name).group(1))


LEGACY_BASELINE_REL = baseline.BASELINE_REL


def legacy_baseline(root: Path) -> frozenset[str]:
    """Rel paths the legacy baseline honours (factory-owned entries excluded)."""
    return baseline.read(root).rels


def in_baseline(rel: str, root: Path) -> bool:
    """Whether the baseline covers `rel` (file entry or `dir/` entry)."""
    return baseline.read(root).covers(rel)


def check_legacy_baseline(root: Path) -> list[Finding]:
    """Baseline hygiene: factory-created entries and an unreadable manifest FAIL,
    malformed lines and an absent manifest WARN, stale entries INFO."""
    data = baseline.read(root)
    findings = [
        Finding("FAIL", LEGACY_BASELINE_REL,
                f"line {e.line}: {e.rel}: factory file cannot be legacy (delete the line)")
        for e in data.owned
    ]
    findings += [Finding("WARN", LEGACY_BASELINE_REL, f"line {n}: {msg}") for n, msg in data.problems]
    if data.manifest == baseline.MANIFEST_BAD and data.ignored:
        findings.append(Finding(
            "FAIL", baseline.MANIFEST_REL,
            f"manifest unreadable; legacy baseline ignored ({len(data.ignored)} entries)"))
    elif data.manifest == baseline.MANIFEST_ABSENT and data.entries:
        findings.append(Finding(
            "WARN", LEGACY_BASELINE_REL,
            f"no {baseline.MANIFEST_REL}: factory-owned entries cannot be told apart; baseline honoured as written"))
    for entry in data.entries:
        if not (root / entry.rel).exists():
            findings.append(Finding(
                "INFO", LEGACY_BASELINE_REL,
                f"line {entry.line}: stale legacy entry {entry.rel} (file gone; delete the line)"))
    return findings


def legacy_count(root: Path) -> int:
    """Existing legacy docs: closed-sprint files plus live baseline entries."""
    active = active_sprint(root)
    rels = {
        p.relative_to(root).as_posix() for p in doc_files(root)
        if is_legacy(p.relative_to(root).as_posix(), active, root)
    }
    data = baseline.read(root)
    rels |= {rel for rel in data.rels if not rel.endswith("/") and (root / rel).is_file()}
    for entry in (rel for rel in data.rels if rel.endswith("/")):
        base = root / entry
        if base.is_dir():
            rels |= {p.relative_to(root).as_posix() for p in base.rglob("*")
                     if p.is_file() and data.covers(p.relative_to(root).as_posix())}
    return len(rels)


def is_legacy(rel: str, active: int | None, root: Path) -> bool:
    """Legacy: listed in the legacy baseline, or a closed-sprint path (below the
    active sprint, all of them without one)."""
    if in_baseline(rel, root):
        return True
    docs = layout(root).docs
    m = re.match(rf"^{re.escape(docs)}/sprint(\d+)(?:/|$)", rel)
    if not m:
        return False
    if active is None:
        return True
    return int(m.group(1)) < active


def check_budgets(root: Path) -> list[Finding]:
    """Budget violations; legacy files report INFO instead of a WARN/FAIL."""
    active = active_sprint(root)
    findings: list[Finding] = []
    for path in doc_files(root):
        rel = path.relative_to(root).as_posix()
        budget = classify(rel, root)
        if budget is None:
            continue
        size = lf_size(path)
        if budget.hard is not None and size > budget.hard:
            level, exceeded = "FAIL", budget.hard
        elif size > budget.soft:
            level, exceeded = "WARN", budget.soft
        else:
            continue
        if is_legacy(rel, active, root):
            level = "INFO"
        if budget.hard is None:
            message = f"{size} bytes over the {budget.soft}-byte warn boundary (soft {budget.soft})"
        else:
            message = (f"{size} bytes over the {exceeded}-byte {level.lower()} boundary"
                       f" (soft {budget.soft} / hard {budget.hard})")
        findings.append(Finding(level, rel, message))
    return findings
