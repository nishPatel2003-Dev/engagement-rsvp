"""Bootstrap slot markers and `TODO(bootstrap)` placeholders in docs.

Project content inside templated docs lives between
`<!-- factory:slot NAME -->` and `<!-- /factory:slot -->`. An unopened,
unclosed or nested marker is a FAIL. A `TODO(bootstrap)` inside a slot is the
unbootstrapped state and reports INFO; one outside any slot is FAIL, because
nothing but a slot is filled by the bootstrap skill. Fenced code and inline
code spans are skipped, so prose may document the markers.
"""

from __future__ import annotations

import re
from pathlib import Path

from doc_tools.budgets import doc_files
from doc_tools.findings import Finding
from doc_tools.links import fence_toggle
from doc_tools.ratchet import level

CHECK = "slots"
TODO = "TODO(bootstrap)"
_OPEN = re.compile(r"<!--\s*factory:slot\s+([\w.-]+)\s*-->")
_CLOSE = re.compile(r"<!--\s*/factory:slot\s*-->")
_INLINE_CODE = re.compile(r"`[^`\n]*`")


def _blank_code(line: str) -> str:
    """The line with inline-code spans blanked (offsets preserved)."""
    return _INLINE_CODE.sub(lambda m: " " * len(m.group()), line)


def check_slots(root: Path) -> list[Finding]:
    findings: list[Finding] = []
    for path in doc_files(root):
        rel = path.relative_to(root).as_posix()
        text = path.read_text(encoding="utf-8", errors="replace")
        if "factory:slot" not in text and TODO not in text:
            continue
        open_slot: tuple[str, int] | None = None
        pending: list[str] = []
        fence: str | None = None
        for number, line in enumerate(text.splitlines(), start=1):
            fence = fence_toggle(fence, line)
            if fence:
                continue
            line = _blank_code(line)
            for token in sorted(
                [(m.start(), "open", m.group(1)) for m in _OPEN.finditer(line)]
                + [(m.start(), "close", "") for m in _CLOSE.finditer(line)]
                + [(m.start(), "todo", "") for m in re.finditer(re.escape(TODO), line)]
            ):
                _pos, kind, name = token
                if kind == "open":
                    if open_slot is not None:
                        findings.append(Finding(
                            level(CHECK), rel,
                            f"line {number}: slot '{name}' opens inside slot "
                            f"'{open_slot[0]}' (line {open_slot[1]})"))
                    open_slot = (name, number)
                elif kind == "close":
                    if open_slot is None:
                        findings.append(Finding(
                            level(CHECK), rel, f"line {number}: slot close without an open"))
                    open_slot = None
                elif open_slot is None:
                    findings.append(Finding(
                        level(CHECK), rel,
                        f"line {number}: {TODO} outside a factory slot"))
                else:
                    pending.append(open_slot[0])
        if open_slot is not None:
            findings.append(Finding(
                level(CHECK), rel, f"slot '{open_slot[0]}' (line {open_slot[1]}) never closes"))
        for name in dict.fromkeys(pending):
            findings.append(Finding("INFO", rel, f"slot '{name}' awaits bootstrap"))
    return findings
