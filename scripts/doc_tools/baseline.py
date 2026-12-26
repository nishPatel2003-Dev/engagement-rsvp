"""Legacy baseline reader: the single owner of its format and path rules.

`legacy_baseline.txt` lists pre-existing files as `relpath<TAB>reason` (`#`
comments); a trailing-slash `dir/<TAB>reason` entry covers every file under it.
An entry naming a file the factory created (manifest class `framework`,
`templated` or `project`; `adopted` files pre-date it) is never legacy: it is reported, not honoured, so a hand edit
cannot silence the factory's own surface; an unreadable manifest honours no
entry at all (fail safe). Standard library only: the
`factory` CLI loads this file by path to parse and write the same format.
Reads are cached per process, keyed on each file's (mtime_ns, size).
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path

BASELINE_REL = "scripts/doc_tools/legacy_baseline.txt"
MANIFEST_REL = ".factory/manifest.json"
# Every manifest class but "adopted" (a pre-existing file kept by `init --adopt`).
FACTORY_OWNED = frozenset({"framework", "templated", "project"})


@dataclass(frozen=True)
class Entry:
    line: int
    rel: str
    reason: str


@dataclass(frozen=True)
class Baseline:
    entries: tuple[Entry, ...]           # honoured entries
    owned: tuple[Entry, ...]             # factory-created paths, never honoured
    problems: tuple[tuple[int, str], ...]  # malformed lines
    manifest: str = "ok"                 # MANIFEST_OK / _ABSENT / _BAD
    ignored: tuple[Entry, ...] = ()      # all entries when the manifest is unreadable
    owned_paths: frozenset[str] = frozenset()  # factory-owned files: never covered

    @property
    def rels(self) -> frozenset[str]:
        return frozenset(e.rel for e in self.entries)

    def covers(self, rel: str) -> bool:
        """Whether `rel` is legacy: a file entry, or under a `dir/` entry
        (factory-owned files never, whatever entry names them)."""
        if rel in self.owned_paths:
            return False
        rels = self.rels
        if rel in rels:
            return True
        parts = rel.split("/")
        return any("/".join(parts[:n]) + "/" in rels for n in range(1, len(parts)))


def normalise_rel(raw: str) -> str | None:
    """POSIX rel with `./`, `//` and `\\` folded; None when empty, absolute or escaping."""
    rel = raw.strip().replace("\\", "/")
    if not rel or rel.startswith("/") or re.match(r"^[A-Za-z]:", rel):
        return None
    parts = [p for p in rel.split("/") if p not in ("", ".")]
    if not parts or ".." in parts:
        return None
    return "/".join(parts)


def parse(text: str) -> tuple[list[Entry], list[tuple[int, str]]]:
    """Well-formed entries (first wins per path) and `(line, problem)` pairs."""
    entries: dict[str, Entry] = {}
    problems: list[tuple[int, str]] = []
    for number, raw in enumerate(text.splitlines(), start=1):
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        rel_part, tab, reason = raw.partition("\t")
        rel = normalise_rel(rel_part)
        if rel is not None and rel_part.strip().replace("\\", "/").endswith("/"):
            rel += "/"
        if rel is None:
            problems.append((number, f"invalid path {rel_part.strip()!r}"))
        elif not tab or not reason.strip():
            problems.append((number, f"{rel}: missing <TAB>reason"))
        elif rel not in entries:
            entries[rel] = Entry(number, rel, reason.strip())
    return list(entries.values()), problems


def _stamp(path: Path) -> tuple[int, int] | None:
    try:
        st = path.stat()
    except OSError:
        return None
    return (st.st_mtime_ns, st.st_size)


MANIFEST_OK, MANIFEST_ABSENT, MANIFEST_BAD = "ok", "absent", "unreadable"


def factory_owned(root: Path) -> tuple[str, frozenset[str]]:
    """Manifest state and the paths the factory created (every class but adopted).

    Absent: a pre-factory repo, nothing known to be factory-owned. Unreadable or
    malformed: the caller must honour no baseline entry (fail safe).
    """
    path = root / MANIFEST_REL
    if not path.exists():
        return MANIFEST_ABSENT, frozenset()
    try:
        files = json.loads(path.read_text(encoding="utf-8"))["files"]
        return MANIFEST_OK, frozenset(
            rel for rel, e in files.items() if e.get("class") in FACTORY_OWNED)
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return MANIFEST_BAD, frozenset()


_CACHE: dict[Path, tuple[object, Baseline]] = {}


def read(root: Path) -> Baseline:
    """The baseline under `root`, cached until the baseline or manifest changes."""
    root = root.resolve()
    key = (_stamp(root / BASELINE_REL), _stamp(root / MANIFEST_REL))
    hit = _CACHE.get(root)
    if hit is not None and hit[0] == key:
        return hit[1]
    try:
        text = (root / BASELINE_REL).read_text(encoding="utf-8-sig")
        entries, problems = parse(text)
    except (FileNotFoundError, NotADirectoryError):
        entries, problems = [], []
    except UnicodeDecodeError:
        entries, problems = [], [(0, "not UTF-8; baseline ignored")]
    state, owned_paths = factory_owned(root)
    if state == MANIFEST_BAD:
        result = Baseline((), (), tuple(problems), state, tuple(entries))
    else:
        result = Baseline(
            tuple(e for e in entries if e.rel not in owned_paths),
            tuple(e for e in entries if e.rel in owned_paths),
            tuple(problems),
            state,
            owned_paths=owned_paths,
        )
    _CACHE[root] = (key, result)
    return result
