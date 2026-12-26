"""PASS cache for project gate steps that declare `cache_paths`.

A project step opts in with `cache_paths = ["web/", ...]` in its
`[[gate.steps]]` table. Its PASS is cached under a key made of the step name,
the sha256 of its `run` command, the git tree SHA at HEAD of every declared
path and an env digest (the sha256 of every `.env*` file directly inside a
declared directory: gitignored inputs, so a change to one misses). Built-in
steps and steps without `cache_paths` are never cached.

The cache is trusted only in a clean primary checkout: a dirty declared path
(tracked or untracked), a linked worktree, unknown git state, a declared path
missing at HEAD or `GATE_NO_CACHE` set to a non-empty value all make the step
uncacheable. State NOT in the key (toolchain versions, installed dependencies
without a lockfile change, generated build state) is covered only by the
compensating rule: run with `GATE_NO_CACHE=1` after such a change.

Key invariant: the key is computed ONCE before the step runs (`probe`), and a
PASS is recorded under exactly that key (`record_key`) only when the key
recomputed after the run still equals it, so an edit made during a long step
never stores an unchecked run's PASS. Recording fails open: a store error
returns False and the step result is untouched.

The store keeps one file per key under
`<root>/.gate_cache/pass/<sha256 of the key>` holding the key text
(`.gate_cache/` belongs in `.gitignore`).
"""

from __future__ import annotations

import contextlib
import hashlib
import os
import tempfile
from pathlib import Path

import gate_common

STORE_DIR = Path(".gate_cache") / "pass"


def _env_digest(base: Path, paths: list[str]) -> str:
    hasher = hashlib.sha256()
    for rel in paths:
        directory = base / rel
        if not directory.is_dir():
            continue
        try:
            names = sorted(
                entry.name for entry in directory.iterdir()
                if entry.name.startswith(".env") and entry.is_file()
            )
        except OSError:
            names = []
        for name in names:
            hasher.update(f"{rel}/{name}".encode("utf-8") + b"\0")
            try:
                hasher.update(hashlib.sha256((directory / name).read_bytes()).digest())
            except OSError:
                hasher.update(b"<unreadable>")
            hasher.update(b"\n")
    return hasher.hexdigest()[:16]


def _clean_rel(rel: str) -> str | None:
    """A declared path as a git pathspec, or None when it escapes the root."""
    value = rel.strip().replace("\\", "/").strip("/")
    if not value or value.startswith("/") or ".." in value.split("/"):
        return None
    return value


def cache_key(step: dict, root: Path | None = None) -> str | None:
    """The cache key for a project step, or None when it must not be cached."""
    paths = step.get("cache_paths")
    if not paths or not isinstance(paths, list):
        return None
    if os.environ.get("GATE_NO_CACHE"):
        return None
    base = gate_common.REPO_ROOT if root is None else root
    state = gate_common.checkout_state(base)
    if not state.known or state.linked:
        return None
    cleaned = [_clean_rel(str(p)) for p in paths]
    if any(p is None for p in cleaned):
        return None
    trees = []
    for rel in cleaned:
        status = gate_common.run_git(base, "status", "--porcelain", "--", rel)
        if status is None or status.strip():
            return None
        tree = gate_common.run_git(base, "rev-parse", f"HEAD:./{rel}")
        if tree is None or not tree.strip():
            return None
        trees.append(f"{rel}={tree.strip()}")
    command = hashlib.sha256(str(step.get("run", "")).encode("utf-8")).hexdigest()[:16]
    return f"{step['name']}:{command}:{','.join(trees)}:{_env_digest(base, cleaned)}"


def _entry_path(base: Path, key: str) -> Path:
    return base / STORE_DIR / hashlib.sha256(key.encode("utf-8")).hexdigest()


def probe(step: dict, root: Path | None = None) -> tuple[str | None, bool]:
    """`(key, hit)`: key None when uncacheable; hit only for a stored entry."""
    base = gate_common.REPO_ROOT if root is None else root
    key = cache_key(step, base)
    if key is None:
        return None, False
    try:
        return key, _entry_path(base, key).read_text(encoding="utf-8") == key
    except (OSError, UnicodeDecodeError):
        return key, False


def _store(base: Path, key: str) -> None:
    entry = _entry_path(base, key)
    entry.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(prefix=".tmp-", dir=str(entry.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(key)
        os.replace(temp_name, entry)
    except BaseException:
        with contextlib.suppress(OSError):
            os.unlink(temp_name)
        raise


def record_key(step: dict, key: str, root: Path | None = None) -> bool:
    """Store `key` only when it still equals the current key; False when the
    step is uncacheable, the inputs changed during the run or the store failed."""
    base = gate_common.REPO_ROOT if root is None else root
    if cache_key(step, base) != key:
        return False
    try:
        _store(base, key)
    except OSError:
        return False
    return True
