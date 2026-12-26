"""Single finding type shared by every doc check."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal


@dataclass(frozen=True)
class Finding:
    level: Literal["FAIL", "WARN", "INFO"]
    path: str
    message: str
