"""Corpus layout constants and file scoping for the doc check.

Single owner of the corpus paths every other doc tool uses; current docs and
tracked text files are scoped here so checks never re-derive them.
"""

from __future__ import annotations

import os
import subprocess
from pathlib import Path

from doc_tools.budgets import active_sprint_dir, doc_files
from doc_tools.config import is_vendored, layout, vendored_skill_dirs

# Layout-dependent paths (archive, in-flight, backlog) come from
# `doc_tools.config.layout(root)`; the allowlists live beside the tools.
IN_FLIGHT_ALLOWLIST_REL = "scripts/doc_tools/in_flight_allowlist.txt"
# live_in_history: current docs linking into the archive (provenance links).
ARCHIVE_INBOUND_ALLOWLIST_REL = "scripts/doc_tools/archive_inbound_links_allowlist.txt"
# archive_layout: unresolvable link targets inside archived docs.
ARCHIVE_TARGETS_ALLOWLIST_REL = "scripts/doc_tools/archive_link_targets_allowlist.txt"
PROSE_ALLOWLIST_REL = "scripts/doc_tools/prose_allowlist.txt"
HISTORY_ALLOWLIST_REL = "scripts/doc_tools/history_allowlist.txt"
SPRINT_REFS_ALLOWLIST_REL = "scripts/doc_tools/sprint_refs_allowlist.txt"
SECRETS_ALLOWLIST_REL = "scripts/doc_tools/secrets_allowlist.txt"
PEOPLE_REL = "scripts/doc_tools/people.txt"
README_REL = "README.md"

# Corpus text files: text suffixes plus the suffixless, case-sensitive
# Makefile, .gitignore and .ignore names.
_TEXT_SUFFIXES = frozenset({
    ".css", ".json", ".md", ".mjs", ".py", ".sh", ".sql",
    ".toml", ".ts", ".tsx", ".txt", ".yaml", ".yml",
})
_TEXT_NAMES = frozenset({"Makefile", ".gitignore", ".ignore"})
_SKIP_DIRS = {".git", ".factory", ".gate_cache", ".venv", "node_modules", ".next", "__pycache__", ".playwright-mcp"}
# Factory-owned state (manifest, gate cache) is never corpus, in git mode too:
# the manifest quotes every rendered path, sprint dirs included.
EXCLUDED_PREFIXES = (".factory/", ".gate_cache/")
# `factory refresh` writes the new template copy of a file it could not merge
# beside it; a hand-merge aid, gitignored and never corpus.
MERGE_COPY_SUFFIX = ".factory-new"


def is_excluded(rel: str) -> bool:
    return (rel.startswith(EXCLUDED_PREFIXES) or rel in (".factory", ".gate_cache")
            or rel.endswith(MERGE_COPY_SUFFIX))


def current_docs(root: Path) -> list[Path]:
    """doc_files() files outside the active sprint dir and the in-flight dir."""
    active = active_sprint_dir(root)
    in_flight = root / layout(root).in_flight
    return [
        p for p in doc_files(root)
        if not _under(p, active) and not _under(p, in_flight)
    ]


def _under(path: Path, base: Path | None) -> bool:
    if base is None:
        return False
    return path == base or base in path.parents


def tracked_files(root: Path) -> list[str]:
    """Tracked files as sorted POSIX-relative paths.

    Inside a git work tree this reads the tracked file list, where untracked
    and gitignored files are absent; in a non-git root it walks the tree and
    cannot distinguish them. Callers that need corpus membership filter
    through `tracked_text_files`.
    """
    try:
        files = _git_files(root)
    except (OSError, subprocess.SubprocessError):
        files = _walk_files(root)
    return sorted(files)


def tracked_text_files(root: Path) -> list[str]:
    """Text files as sorted POSIX-relative paths.

    Inside a git work tree this reads tracked plus non-ignored untracked
    files, so a new text file is checked before its first commit; in a
    non-git root it walks the tree and cannot distinguish them. Text is
    chosen by suffix plus the suffixless Makefile, .gitignore and .ignore;
    the layout's archive dir (top-level rule only), the intake dir, vendored
    Superpowers skill dirs (`.factory/superpowers.json`), lockfiles,
    package-lock.json and notebook files never enter the corpus. A notebook
    tree's other text files do enter, so a check that leaves them out scopes
    that tree itself.
    """
    lay = layout(root)
    vendored = vendored_skill_dirs(root)
    return sorted(
        rel for rel in candidate_files(root)
        if _is_text(rel, lay.archive) and not _is_intake(rel, lay.intake)
        and not is_vendored(rel, vendored))


def candidate_files(root: Path) -> list[str]:
    """Tracked plus non-ignored untracked files (walk fallback outside git)."""
    try:
        return sorted(_git_files(root, cached=True, others=True))
    except (OSError, subprocess.SubprocessError):
        return sorted(_walk_files(root))


def _git_files(root: Path, cached: bool = False, others: bool = False) -> list[str]:
    """Git's file list as POSIX-relative paths, NUL-safe.

    Default mode reads the tracked (cached) list only. `others` adds
    untracked files, `--exclude-standard` keeping the gitignored ones out;
    the two modes agree on tracked files, so both callers see one answer.
    """
    command = ["git", "ls-files", "-z"]
    if cached or others:
        command += ["--cached"]
    if others:
        command += ["--others", "--exclude-standard"]
    proc = subprocess.run(
        command,
        cwd=str(root), check=True, capture_output=True, timeout=60,
    )
    return [
        rel for rel in proc.stdout.decode("utf-8", errors="replace").split("\0")
        if rel and not is_excluded(rel)
    ]


def _walk_files(root: Path) -> list[str]:
    found: list[str] = []
    for base, dirs, names in os.walk(root):
        dirs[:] = [d for d in dirs if d not in _SKIP_DIRS]
        for name in names:
            rel = (Path(base) / name).relative_to(root).as_posix()
            if not is_excluded(rel):
                found.append(rel)
    return found


def _is_intake(rel: str, intake: str) -> bool:
    """Raw bootstrap source material: exempt from every doc check (like the archive)."""
    return rel == intake or rel.startswith(intake + "/")


def _is_text(rel: str, archive: str) -> bool:
    """Corpus membership for a POSIX-relative path: format tracked above."""
    if rel == archive or rel.startswith(archive + "/"):
        return False
    name = rel.rsplit("/", 1)[-1]
    lowered = name.lower()
    if lowered.endswith((".ipynb", ".lock")) or lowered == "package-lock.json":
        return False
    if name in _TEXT_NAMES:
        return True
    return Path(name).suffix.lower() in _TEXT_SUFFIXES
