"""Secret material and forbidden paths in the repository.

Scans every tracked plus non-ignored untracked file (a walk outside git) for
credential-shaped strings, and reports any such file whose path matches a
`[security] forbidden_paths` glob. Findings name the file, line and kind,
never the matched value. A line that fullmatches a
`secrets_allowlist.txt` entry (relpath<TAB>regex<TAB>reason) is kept; stale
entries are reported. Binary files, lockfiles and files over 2 MB are skipped.
"""

from __future__ import annotations

import fnmatch
import re
from pathlib import Path

from doc_tools.allowlist import is_allowed, load_allowlist, stale
from doc_tools.config import load
from doc_tools.findings import Finding
from doc_tools.layout import SECRETS_ALLOWLIST_REL, candidate_files
from doc_tools.ratchet import level

CHECK = "secrets"
_MAX_BYTES = 2 * 1024 * 1024
_SKIP_SUFFIXES = (".lock", ".png", ".jpg", ".jpeg", ".gif", ".ico", ".pdf", ".woff", ".woff2")
_SKIP_NAMES = frozenset({"package-lock.json"})

# Whole-value placeholders only: a placeholder word may take one generic
# suffix (`test-key`), never an arbitrary tail (`testkey_9f8a...` is flagged).
_PLACEHOLDER = re.compile(
    r"(?i)^(?:\.\.\.|x+|\*+|<[^>]*>|\$\{[^}]*\}|\$[A-Z_][A-Z0-9_]*|\{\{[^}]*\}\}|"
    r"changeme|redacted|"
    r"(?:your|my)[-_](?:api[-_]?)?(?:value|key|secret|token|password)(?:[-_]here)?|"
    r"(?:test|example|dummy|fake|placeholder|sample)"
    r"(?:[-_](?:api[-_]?)?(?:value|key|secret|token|password))?)$")

PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("private key", re.compile(r"-----BEGIN (?:RSA |EC |DSA |OPENSSH |PGP |ENCRYPTED )?PRIVATE KEY(?: BLOCK)?-----")),
    ("AWS access key id", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("GitHub token", re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{60,})\b")),
    ("Slack token", re.compile(r"\bxox[abposr]-[A-Za-z0-9-]{10,}\b")),
    ("Google API key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
    ("OpenAI-style key", re.compile(r"\bsk-(?:proj-)?[A-Za-z0-9_-]{32,}\b")),
    ("JWT", re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b")),
    ("credential URL", re.compile(r"\b[a-z][a-z0-9+.-]*://[^/\s:@]+:([^/\s:@]{6,})@")),
)

# key = value assignments whose key names a secret; the value is judged
# against _PLACEHOLDER so documented examples pass.
# A value naming a file (a path to where a secret lives) is not the secret.
_FILE_REF = re.compile(r"^[\w./~-]+\.(?:txt|md|json|toml|ya?ml|pem|key|env|cfg|ini|tsv|csv)$", re.I)

_SECRET_KEY = (
    r"(?i)\b[\w.-]*(?:password|passwd|secret|api[_-]?key|access[_-]?token|auth[_-]?token|"
    r"client[_-]?secret|private[_-]?key)[\w.-]*[\"']?\s*[:=]\s*")
_QUOTED = re.compile(_SECRET_KEY + r"[\"']([^\"'\s]{8,})[\"']")
# Unquoted (ini/cfg/shell/YAML) values must look like a token - letters and
# digits, no code punctuation - so `api_key = settings.api_key` is not a hit.
_UNQUOTED = re.compile(_SECRET_KEY + r"([A-Za-z0-9_+/=-]{8,})(?=$|[\s#,;])")
_HAS_DIGIT_AND_LETTER = re.compile(r"(?=.*\d)(?=.*[A-Za-z])")


def _forbidden(rel: str, globs: list[str]) -> str | None:
    name = rel.rsplit("/", 1)[-1]
    for glob in globs:
        if fnmatch.fnmatchcase(rel, glob) or fnmatch.fnmatchcase(name, glob):
            return glob
    return None


def _read(path: Path) -> str | None:
    try:
        if path.stat().st_size > _MAX_BYTES:
            return None
        data = path.read_bytes()
    except OSError:
        return None
    if b"\0" in data:
        return None
    return data.decode("utf-8", errors="replace")


def scan_text(text: str) -> list[tuple[int, str]]:
    """(line, kind) per credential-shaped string; values are never returned."""
    hits: list[tuple[int, str]] = []
    for number, line in enumerate(text.splitlines(), start=1):
        for kind, pattern in PATTERNS:
            if pattern.search(line):
                hits.append((number, kind))
        values = [m.group(1) for m in _QUOTED.finditer(line)]
        values += [
            m.group(1) for m in _UNQUOTED.finditer(line)
            if _HAS_DIGIT_AND_LETTER.match(m.group(1))
        ]
        if any(not _PLACEHOLDER.match(v) and not _FILE_REF.match(v) for v in values):
            hits.append((number, "secret assignment"))
    return hits


def check_secrets(root: Path) -> list[Finding]:
    entries, findings = load_allowlist(root, SECRETS_ALLOWLIST_REL, CHECK)
    used: set[int] = set()
    globs = list(load(root)["security"]["forbidden_paths"])
    for rel in candidate_files(root):
        glob = _forbidden(rel, globs)
        if glob is not None:
            findings.append(Finding(
                level(CHECK), rel,
                f"path matches [security] forbidden_paths '{glob}'; remove it and gitignore it"))
        name = rel.rsplit("/", 1)[-1]
        if name in _SKIP_NAMES or name.lower().endswith(_SKIP_SUFFIXES):
            continue
        if rel == SECRETS_ALLOWLIST_REL:
            continue
        text = _read(root / rel)
        if text is None:
            continue
        lines = text.splitlines()
        for number, kind in scan_text(text):
            index = is_allowed(entries, rel, lines[number - 1])
            if index is not None:
                used.add(index)
                continue
            findings.append(Finding(
                level(CHECK), rel, f"line {number}: possible {kind} (value not shown)"))
    findings.extend(stale(entries, used, SECRETS_ALLOWLIST_REL, CHECK))
    return findings
