"""Per-check severity for the doc check.

Each registered check reads one severity here; a clean check is ratcheted to
FAIL and one still being brought to zero stays at WARN. No check hard-codes its
own severity.
"""

from __future__ import annotations

from typing import Literal

Severity = Literal["WARN", "FAIL"]

RATCHET: dict[str, Severity] = {
    "policy_numbers": "FAIL",
    "mutable_status": "FAIL",
    "history_markers": "FAIL",
    "sprint_refs": "FAIL",
    "archive_layout": "FAIL",
    "live_in_history": "FAIL",
    "ownership_headers": "FAIL",
    "entry_points": "FAIL",
    "sprint_team": "FAIL",
    "secrets": "FAIL",
    "slots": "FAIL",
    "required_docs": "FAIL",
}


def level(check: str) -> Severity:
    """Severity registered for `check`; an unregistered check reports WARN."""
    return RATCHET.get(check, "WARN")
