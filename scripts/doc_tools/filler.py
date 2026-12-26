"""Report-only filler phrase count for active budgeted docs (never WARN/FAIL)."""

from __future__ import annotations

import re
from pathlib import Path

from doc_tools.budgets import active_sprint, classify, doc_files, is_legacy
from doc_tools.findings import Finding

FILLER_PHRASES: tuple[str, ...] = (
    "this section describes",
    "in summary",
    "it is important to note",
    "as mentioned above",
    "in this document",
    "it should be noted",
    "needless to say",
    "as previously mentioned",
    "in conclusion",
    "this document describes",
)

_FILLER_PATTERNS = tuple(
    re.compile(r"\b" + re.escape(phrase) + r"\b", re.IGNORECASE)
    for phrase in FILLER_PHRASES
)


def count_filler(text: str) -> int:
    """Non-overlapping, case-insensitive whole-phrase occurrences."""
    return sum(len(pattern.findall(text)) for pattern in _FILLER_PATTERNS)


def check_filler(root: Path) -> list[Finding]:
    active = active_sprint(root)
    findings: list[Finding] = []
    for path in doc_files(root):
        rel = path.relative_to(root).as_posix()
        if classify(rel, root) is None or is_legacy(rel, active, root):
            continue
        count = count_filler(path.read_text(encoding="utf-8", errors="replace"))
        if count:
            findings.append(Finding("INFO", rel, f"{count} filler phrases (count only)"))
    return findings
