"""Flag dated, B-ID and sprint/day/task prose in code comments and docstrings.

The prose allowlist has one entry per line as relpath<TAB>regex, keyed on the
hit's comment or docstring text rather than the whole source line. A hit is
allowed when the entry relpath equals the hit relpath and
re.fullmatch(regex, hit text) matches. Blank lines and lines starting with #
are ignored; malformed and stale entries produce WARN findings. One INFO
finding reports the prose trend.

Block comments are scanned for the listed code suffixes.
"""

from __future__ import annotations

import ast
import io
import os
import re
import subprocess
import tokenize
from dataclasses import dataclass
from pathlib import Path

from doc_tools.findings import Finding
from doc_tools.config import is_vendored, layout, vendored_skill_dirs
from doc_tools.layout import PROSE_ALLOWLIST_REL, is_excluded

_ALLOWLIST_REL = PROSE_ALLOWLIST_REL
_SUFFIXES = frozenset(
    {".py", ".ts", ".tsx", ".js", ".jsx", ".mjs", ".sh", ".sql"})
_MARKERS = {
    ".py": "#",
    ".sh": "#",
    ".ts": "//",
    ".tsx": "//",
    ".js": "//",
    ".jsx": "//",
    ".mjs": "//",
    ".sql": "--",
}
_BLOCKS = {
    ".ts": ("/*", "*/"),
    ".tsx": ("/*", "*/"),
    ".js": ("/*", "*/"),
    ".jsx": ("/*", "*/"),
    ".mjs": ("/*", "*/"),
    ".sql": ("/*", "*/"),
}
_TEMPLATE_SUFFIXES = frozenset({".ts", ".tsx", ".js", ".jsx", ".mjs"})
_PRUNE_DIRS = frozenset(
    {".git", ".venv", "node_modules", "__pycache__", ".next", "dist", "build", "coverage",
     ".factory", ".gate_cache"})
_PATTERNS = (
    ("date", re.compile(r"20\d\d-\d\d-\d\d")),
    ("B-ID", re.compile(r"\bB-\d+\b")),
    ("task", re.compile(r"\b(Day \d+|sprint\d+|T\d+|D\d+[a-z]?)\b")),
    (
        "task",
        re.compile(
            r"\b(Day[- ]\d+|Sprint[- ]\d+|Task[- ]\d+|Step[- ]\d+|round[- ]\d+)\b",
            re.IGNORECASE,
        ),
    ),
)


@dataclass(frozen=True)
class _Hit:
    relpath: str
    line: int
    text: str
    kind: str
    match: str


@dataclass(frozen=True)
class _Segment:
    """One comment or docstring line as the prose check reads it."""

    line: int
    kind: str
    text: str
    source: str


@dataclass(frozen=True)
class _AllowEntry:
    relpath: str
    line: int
    pattern: re.Pattern[str]


def _git_files(root: Path) -> list[str] | None:
    """Git's non-ignored text file list, tracked plus untracked, or None.

    One git invocation lists tracked plus untracked non-ignored files, so the
    result is a superset of the cached-only list and no tracked input is lost;
    a new code file is scanned before its first commit, and gitignored files
    stay out via `--exclude-standard`. None selects the unpruned walk fallback
    when git fails or is absent.
    """
    try:
        proc = subprocess.run(
            ["git", "ls-files", "--cached", "--others", "--exclude-standard"],
            cwd=root,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=60,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    if proc.returncode != 0:
        return None
    return [rel for rel in proc.stdout.splitlines() if not is_excluded(rel)]


def _walk_files(root: Path):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [name for name in dirnames if name not in _PRUNE_DIRS]
        for filename in filenames:
            yield Path(dirpath, filename).relative_to(root).as_posix()


def code_files(root: Path) -> list[str]:
    """POSIX relpaths of the code files this check scans."""
    return [rel for rel, _path in _code_paths(root)]


def _code_paths(root: Path):
    archive = layout(root).archive + "/"
    vendored = vendored_skill_dirs(root)
    names = _git_files(root)
    if names is None:
        names = _walk_files(root)
    seen: set[str] = set()
    for name in names:
        rel = Path(name)
        if rel.suffix.lower() not in _SUFFIXES or rel.as_posix().startswith(archive):
            continue
        if is_vendored(rel.as_posix(), vendored):
            continue
        posix = rel.as_posix()
        if posix in seen:
            continue
        seen.add(posix)
        path = root / name
        if path.is_file():
            yield posix, path


def _read_text(path: Path) -> str | None:
    try:
        text = path.read_text(encoding="utf-8-sig", errors="replace")
    except OSError:
        return None
    return None if "\0" in text else text


def _template_close(line: str, start: int) -> int:
    i = start
    while i < len(line):
        if line[i] == "\\":
            i += 2
            continue
        if line[i] == "`":
            return i
        i += 1
    return -1


def _comment_segments(
    line: str,
    marker: str,
    block: tuple[str | None, str | None],
    in_block: bool,
    suffix: str,
    in_template: bool = False,
) -> tuple[list[str], bool, bool]:
    block_start, block_end = block
    template = suffix in _TEMPLATE_SUFFIXES
    quote_chars = ("'", '"') if template else ("'", '"', "`")
    escape = "\\"
    segments: list[str] = []
    current: list[str] = []
    quote = None
    i = 0
    while i < len(line):
        if in_block:
            end = line.find(block_end, i)
            if end == -1:
                current.append(line[i:])
                i = len(line)
                break
            current.append(line[i:end + len(block_end)])
            segments.append("".join(current))
            current = []
            in_block = False
            i = end + len(block_end)
            continue
        if in_template:
            end = _template_close(line, i)
            if end == -1:
                i = len(line)
                break
            in_template = False
            i = end + 1
            continue
        ch = line[i]
        if quote:
            if ch == escape:
                i += 2
                continue
            if ch == quote:
                quote = None
            i += 1
            continue
        if ch == escape:
            i += 2
            continue
        if ch in quote_chars:
            quote = ch
            i += 1
            continue
        if template and ch == "`":
            end = _template_close(line, i + 1)
            if end == -1:
                in_template = True
                i = len(line)
                break
            i = end + 1
            continue
        if block_start and line.startswith(block_start, i):
            in_block = True
            current = [block_start]
            i += len(block_start)
            continue
        if line.startswith(marker, i):
            if (
                marker == "#"
                and i > 0
                and not (line[i - 1].isspace() or line[i - 1] in ";|&(")
            ):
                i += 1
                continue
            segments.append(line[i:])
            break
        i += 1
    if current:
        segments.append("".join(current))
    return segments, in_block, in_template


def _python_comments(text: str) -> list[tuple[int, str]]:
    comments: list[tuple[int, str]] = []
    try:
        for tok in tokenize.generate_tokens(io.StringIO(text).readline):
            if tok.type != tokenize.COMMENT:
                continue
            if tok.start[0] == 1 and tok.string.startswith("#!"):
                continue
            comments.append((tok.start[0], tok.string))
    except (tokenize.TokenError, IndentationError, SyntaxError):
        pass
    return comments


def _python_docstrings(text: str) -> list[tuple[int, int]]:
    try:
        tree = ast.parse(text)
    except (SyntaxError, ValueError):
        return []
    spans: list[tuple[int, int]] = []
    for node in ast.walk(tree):
        if not isinstance(
            node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)
        ):
            continue
        if not node.body:
            continue
        first = node.body[0]
        value = getattr(first, "value", None)
        if (
            isinstance(first, ast.Expr)
            and isinstance(value, ast.Constant)
            and isinstance(value.value, str)
        ):
            start = first.lineno
            end = getattr(first, "end_lineno", None) or start
            spans.append((start, end))
    return spans


def _match(relpath: str, line: int, text: str, prose: str) -> list[_Hit]:
    hits: list[_Hit] = []
    seen: set[tuple[str, str]] = set()
    for kind, pattern in _PATTERNS:
        found = pattern.search(prose)
        if not found:
            continue
        key = (kind, found.group(0))
        if key in seen:
            continue
        seen.add(key)
        hits.append(_Hit(relpath, line, text, kind, found.group(0)))
    return hits


def _python_segments(text: str, lines: list[str]) -> list[_Segment]:
    segments = [
        _Segment(line, "comment", comment, comment)
        for line, comment in _python_comments(text)
    ]
    for start, end in _python_docstrings(text):
        for line in range(start, end + 1):
            if line <= len(lines):
                raw = lines[line - 1]
                segments.append(_Segment(line, "docstring", raw.strip(), raw))
    return segments


def _comment_file_segments(path: Path, lines: list[str]) -> list[_Segment]:
    suffix = path.suffix.lower()
    marker = _MARKERS[suffix]
    block = _BLOCKS.get(suffix, (None, None))
    in_block = False
    in_template = False
    segments: list[_Segment] = []
    for line, raw in enumerate(lines, start=1):
        if line == 1 and raw.startswith("#!"):
            continue
        found, in_block, in_template = _comment_segments(
            raw, marker, block, in_block, suffix, in_template)
        for segment in found:
            segments.append(_Segment(line, "comment", segment.strip(), segment))
    return segments


def _segments(path: Path, text: str) -> list[_Segment]:
    lines = text.splitlines()
    if path.suffix.lower() == ".py":
        return _python_segments(text, lines)
    return _comment_file_segments(path, lines)


def owns(path: Path) -> bool:
    """Whether the prose check reads this file's comments and docstrings."""
    return path.suffix.lower() in _SUFFIXES


def reported_lines_from_text(path: Path, text: str) -> set[int]:
    """Line numbers in `text` whose content the prose check judges.

    Only a suffix the prose check reads has such lines; a code file's other
    lines - statements and string literals - are not prose's subject, so a
    second check may scan them without overlap.
    """
    if not owns(path):
        return set()
    return {segment.line for segment in _segments(path, text)}


def _scan(root: Path) -> tuple[list[_Hit], int, int, int]:
    hits: list[_Hit] = []
    comment_lines = 0
    docstring_lines = 0
    code_lines = 0
    for relpath, path in _code_paths(root):
        text = _read_text(path)
        if text is None:
            continue
        code_lines += len(text.splitlines())
        segments = _segments(path, text)
        comment_lines += len(
            {segment.line for segment in segments if segment.kind == "comment"})
        docstring_lines += len(
            {segment.line for segment in segments if segment.kind == "docstring"})
        for segment in segments:
            hits.extend(
                _match(relpath, segment.line, segment.text, segment.source))
    return hits, comment_lines, docstring_lines, code_lines


def _load_allowlist(
    root: Path,
) -> tuple[list[_AllowEntry], list[Finding]]:
    entries: list[_AllowEntry] = []
    warnings: list[Finding] = []
    try:
        text = (root / _ALLOWLIST_REL).read_text(encoding="utf-8", errors="replace")
    except OSError:
        return entries, warnings
    for number, line in enumerate(text.splitlines(), start=1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        relpath, separator, regex = line.partition("\t")
        if not separator:
            warnings.append(Finding(
                "WARN", _ALLOWLIST_REL, f"line {number}: missing tab"))
            continue
        try:
            pattern = re.compile(regex)
        except re.error as exc:
            warnings.append(Finding(
                "WARN", _ALLOWLIST_REL, f"line {number}: invalid regex ({exc})"))
            continue
        entries.append(_AllowEntry(relpath, number, pattern))
    return entries, warnings


def check_prose(root: Path) -> list[Finding]:
    allowlist, warnings = _load_allowlist(root)
    hits, comment_lines, docstring_lines, code_lines = _scan(root)
    findings = list(warnings)
    used = [False] * len(allowlist)
    for hit in hits:
        allowed = False
        for index, entry in enumerate(allowlist):
            if entry.relpath != hit.relpath:
                continue
            if entry.pattern.fullmatch(hit.text):
                used[index] = True
                allowed = True
        if allowed:
            continue
        findings.append(Finding(
            "FAIL", hit.relpath, f"line {hit.line}: {hit.kind} '{hit.match}'"))
    for index, entry in enumerate(allowlist):
        if not used[index]:
            findings.append(Finding(
                "WARN",
                _ALLOWLIST_REL,
                f"line {entry.line}: stale entry '{entry.pattern.pattern}' "
                f"for {entry.relpath} matches no hit; delete the entry "
                "(the list shrinks as flagged prose is removed)",
            ))
    ratio = (
        100.0 * (comment_lines + docstring_lines) / code_lines if code_lines else 0.0
    )
    findings.append(Finding(
        "INFO",
        "code",
        f"comment lines {comment_lines}, docstring lines {docstring_lines}, "
        f"{ratio:.1f}% of {code_lines} physical lines",
    ))
    return findings
