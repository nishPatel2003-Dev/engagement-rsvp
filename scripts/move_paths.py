"""Move the files a path map names and rewrite the references they leave.

One path map drives the whole migration: the tool validates every move before
touching the tree, moves files with `git mv`, then rewrites tracked references
at their new paths. Markdown links are resolved from a file's old location,
mapped, and re-relativised from its new location; literal paths in text and
code files move with them; notebook edits touch only link targets in Markdown
cells. An archived file changes link targets only. A dry run reports the plan
and changes nothing. A re-run on an already migrated tree is not part of the
contract: it is a no-op for the tree except literal tokens that name an old
path deliberately (synthetic fixtures quoting old paths, allowlist rows
quoting identifiers), which the rewriter cannot tell from content and rewrites
again. Recovery reads staged rename pairs from git's index: a run interrupted
after its moves are staged but before its rewrites are written re-runs to
completion, while a run whose moves were committed before its rewrites
completed leaves no recovery evidence and cannot be repaired by a re-run. The
whole plan is validated before the first move so that second state does not
arise.
"""

from __future__ import annotations

import argparse
import json
import posixpath
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

from doc_tools.archive import MapEntry, parse_path_map
from doc_tools.config import ConfigError, default_root, layout
from doc_tools.links import fence_toggle

PROJECT_ROOT = default_root()
try:
    _LAYOUT = layout(PROJECT_ROOT)
except ConfigError as _exc:  # surfaced by main(); constants fall back to defaults
    _LAYOUT = None
    _CONFIG_ERROR: str | None = str(_exc)
else:
    _CONFIG_ERROR = None
ARCHIVE_DIR = _LAYOUT.archive if _LAYOUT else "archive"
ARCHIVE_INDEX = _LAYOUT.archive_index if _LAYOUT else "archive/README.md"
PATH_MAP_REL = _LAYOUT.path_map if _LAYOUT else "archive/path_map.tsv"
_DOCS_DIR = _LAYOUT.docs if _LAYOUT else "docs"
BEGIN_MARKER = "<!-- BEGIN ARCHIVE INDEX -->"
END_MARKER = "<!-- END ARCHIVE INDEX -->"
BANNER = (
    "Historical record \u2014 not current guidance; "
    f"current facts live in [{_DOCS_DIR}/](../{_DOCS_DIR}/)."
)
# Literal paths are rewritten as repo-relative tokens only.
_OUTER_PREFIXES = ("",)
INCOMPLETE = (
    "apply incomplete: fix the cause and re-run; "
    "recovery reads staged renames only")
_SKIP_NAMES = frozenset({"package-lock.json"})
_SKIP_SUFFIXES = (".lock",)

_INLINE_CODE = re.compile(r"`[^`\n]*`")
_INLINE_LINK = re.compile(r"\]\(([^)]*)\)")
_REF_DEF = re.compile(r"^\s{0,3}\[[^\]]+\]:\s*(.*)$")
_EXTERNAL = re.compile(r"^(?:[A-Za-z][A-Za-z0-9+.-]*:|//)")
_NUMBER = re.compile(r"^-?(?:0|[1-9]\d*)(?:\.\d+)?(?:[eE][+-]?\d+)?$")
_PLACEHOLDER_TOKEN = re.compile(r"^[A-Z][A-Z0-9_-]*$")
_SPRINT = re.compile(r"sprint\d{1,2}(?!\d)")
_TITLE = re.compile(r"^#\s+(.+?)\s*#*\s*$")
_JSON_WS = " \t\r\n"


def _dirname(rel: str) -> str:
    return rel.rsplit("/", 1)[0] if "/" in rel else "."


def _under_archive(rel: str) -> bool:
    return rel == ARCHIVE_DIR or rel.startswith(ARCHIVE_DIR + "/")


def map_path(rel: str, entries: list[MapEntry]) -> str | None:
    """New path for an exact file or a directory-prefix entry, else None.

    An exact entry wins over a directory prefix, and a prefix entry matches
    only at a path-segment boundary, so `docs/one/` never matches
    `docs/onehundred/`. A `removed` entry maps nothing.
    """
    for entry in entries:
        if entry.kind == "removed" or entry.old.endswith("/"):
            continue
        if rel == entry.old:
            return entry.new
    for entry in entries:
        if entry.kind == "removed" or not entry.old.endswith("/"):
            continue
        base = entry.old[:-1]
        if rel == base:
            return entry.new
        if rel.startswith(entry.old):
            return entry.new + rel[len(entry.old):]
    return None


def rewrite_literals(
    text: str,
    entries: list[MapEntry],
    prefixes: tuple[str, ...] = _OUTER_PREFIXES,
) -> str:
    """Rewrite literal path tokens for every move and legacy entry.

    Each entry is offered with every prefix: project-relative and, by
    default, monorepo-root-relative. A token must start at a path boundary:
    it is skipped when a path character precedes it, so a `src/...` row never
    matches inside an already-correct `batch/src/...`. An explicit `./` lead
    is the project root and still matches; `../` is a different location and
    does not. A file token never matches a longer name that starts with it,
    and a bare directory token never matches a longer number, so
    `run.ps1.bak` and a ten-segment sibling directory stay put.
    """
    alternatives: list[tuple[str, str, bool]] = []
    for entry in entries:
        if entry.kind == "removed":
            continue
        if entry.old.endswith("/"):
            for prefix in prefixes:
                alternatives.append(
                    (prefix + entry.old, prefix + entry.new, False))
                alternatives.append(
                    (prefix + entry.old[:-1], prefix + entry.new[:-1], True))
        else:
            for prefix in prefixes:
                alternatives.append((prefix + entry.old, prefix + entry.new, True))
    if not alternatives:
        return text
    alternatives.sort(key=lambda item: len(item[0]), reverse=True)
    # A token may follow an explicit "./" (the project root) or any character
    # that is not part of a path; a preceding "/", "\", ".", "-" or word
    # character means the token is a suffix of a longer path and must stay.
    pattern = re.compile(
        r"(?P<lead>(?<![A-Za-z0-9_./\\-])(?:\./)?)(?:"
        + "|".join(
            re.escape(old)
            + (r"(?![A-Za-z0-9_/\\-]|\.[A-Za-z0-9])" if trailing else "")
            for old, _new, trailing in alternatives
        )
        + r")"
    )
    mapping = {old: new for old, new, _trailing in alternatives}

    def _sub(match: re.Match[str]) -> str:
        return match.group("lead") + mapping[match.group(0)[len(match.group("lead")):]]

    return pattern.sub(_sub, text)


def _first_space(text: str) -> int:
    for index, char in enumerate(text):
        if char.isspace():
            return index
    return -1


def _before_title(rest: str) -> str:
    """The path continuation before a bracketed link's optional title."""
    if rest[:1].isspace():
        return ""
    cut = _first_space(rest)
    return rest if cut < 0 else rest[:cut]


def _rewrite_target(
    target: str,
    src_old: str,
    src_new: str,
    entries: list[MapEntry],
) -> str:
    """One Markdown link target, re-relativised for the file's new location."""
    core = target.strip()
    if not core or core.startswith("#") or _EXTERNAL.match(core):
        return target
    lead = target[:len(target) - len(target.lstrip())]
    trail = target[len(target.rstrip()):]
    if (core.startswith("<") and core.endswith(">")
            and "/" not in core and "." not in core):
        return target
    bracketed = core.startswith("<") and ">" in core
    if bracketed:
        end = core.index(">")
        inner, rest = core[1:end], core[end + 1:]
        if (_PLACEHOLDER_TOKEN.match(inner)
                or "NN" in inner or "NN" in _before_title(rest)):
            return target
        path = inner
    else:
        cut = _first_space(core)
        path, rest = (core, "") if cut < 0 else (core[:cut], core[cut:])
    if not path or path.startswith("/") or path.startswith("?"):
        return target
    if "<" in path or ">" in path or "NN" in path:
        return target
    file_part, separator, fragment = path.partition("#")
    if not file_part or _EXTERNAL.match(file_part):
        return target
    old_abs = posixpath.normpath(posixpath.join(_dirname(src_old), file_part))
    if old_abs == ".." or old_abs.startswith("../"):
        return target
    directory = file_part.endswith("/")
    mapped = map_path(old_abs, entries)
    if mapped is None and src_old == src_new:
        return target
    target_abs = mapped.rstrip("/") if mapped is not None else old_abs
    new_rel = posixpath.relpath(target_abs, _dirname(src_new))
    if directory and not new_rel.endswith("/"):
        new_rel += "/"
    new_path = new_rel + separator + fragment
    rebuilt = f"<{new_path}>" if bracketed else new_path
    return lead + rebuilt + rest + trail


def _link_spans(body: str) -> list[tuple[int, int, int, int]]:
    """(outer start, outer end, target start, target end) per link target."""
    masked = _INLINE_CODE.sub(lambda match: " " * len(match.group(0)), body)
    definition = _REF_DEF.match(masked)
    if definition:
        return [(definition.start(1), definition.end(1),
                 definition.start(1), definition.end(1))]
    return [
        (match.start(), match.end(), match.start(1), match.end(1))
        for match in _INLINE_LINK.finditer(masked)
    ]


def _rewrite_line(
    body: str,
    src_old: str,
    src_new: str,
    entries: list[MapEntry],
    links_only: bool,
) -> str:
    spans = _link_spans(body)
    pieces: list[str] = []
    cursor = 0
    for outer_start, outer_end, target_start, target_end in spans:
        segment = body[cursor:outer_start]
        if not links_only:
            segment = rewrite_literals(segment, entries)
        target = body[target_start:target_end]
        pieces.append(segment)
        pieces.append(body[outer_start:target_start])
        pieces.append(_rewrite_target(target, src_old, src_new, entries))
        pieces.append(body[target_end:outer_end])
        cursor = outer_end
    tail = body[cursor:]
    if not links_only:
        tail = rewrite_literals(tail, entries)
    pieces.append(tail)
    return "".join(pieces)


def _split_ending(raw: str) -> tuple[str, str]:
    body = raw.rstrip("\r\n")
    return body, raw[len(body):]


def rewrite_markdown(
    text: str,
    src_old: str,
    src_new: str,
    entries: list[MapEntry],
    links_only: bool,
) -> str:
    """Rewrite a Markdown file; `links_only` keeps fenced and plain paths.

    Link targets always move. With `links_only` false - a current doc - the
    literal paths outside the link targets move too, fenced blocks included.
    Line endings and every other byte are preserved.
    """
    out: list[str] = []
    fence: str | None = None
    for raw in text.splitlines(keepends=True):
        body, ending = _split_ending(raw)
        fence = fence_toggle(fence, body)
        if fence:
            if not links_only:
                body = rewrite_literals(body, entries)
        else:
            body = _rewrite_line(body, src_old, src_new, entries, links_only)
        out.append(body + ending)
    return "".join(out)


@dataclass(frozen=True)
class _Node:
    """One JSON value with the span of its raw text."""

    kind: str
    value: object
    start: int
    end: int
    items: tuple = ()


def _skip_ws(raw: str, index: int) -> int:
    while index < len(raw) and raw[index] in _JSON_WS:
        index += 1
    return index


def _parse_string(raw: str, index: int) -> tuple[_Node, int]:
    if index >= len(raw) or raw[index] != '"':
        raise ValueError("expected a JSON string")
    cursor = index + 1
    escaped = False
    while cursor < len(raw):
        char = raw[cursor]
        if escaped:
            escaped = False
        elif char == "\\":
            escaped = True
        elif char == '"':
            break
        cursor += 1
    else:
        raise ValueError("unterminated JSON string")
    try:
        value = json.loads(raw[index:cursor + 1])
    except json.JSONDecodeError as exc:
        raise ValueError("invalid JSON string") from exc
    return _Node("string", value, index, cursor + 1), cursor + 1


def _parse_value(raw: str, index: int) -> tuple[_Node, int]:
    index = _skip_ws(raw, index)
    if index >= len(raw):
        raise ValueError("truncated JSON")
    char = raw[index]
    if char == '"':
        return _parse_string(raw, index)
    if char == "{":
        start = index
        index = _skip_ws(raw, index + 1)
        items: list[tuple[str, _Node]] = []
        if index < len(raw) and raw[index] == "}":
            return _Node("object", None, start, index + 1, ()), index + 1
        while True:
            key, index = _parse_string(raw, index)
            index = _skip_ws(raw, index)
            if index >= len(raw) or raw[index] != ":":
                raise ValueError("expected ':' in JSON object")
            value, index = _parse_value(raw, index + 1)
            items.append((key.value, value))
            index = _skip_ws(raw, index)
            if index < len(raw) and raw[index] == ",":
                index = _skip_ws(raw, index + 1)
                continue
            if index < len(raw) and raw[index] == "}":
                return _Node("object", None, start, index + 1,
                             tuple(items)), index + 1
            raise ValueError("expected ',' or '}' in JSON object")
    if char == "[":
        start = index
        index = _skip_ws(raw, index + 1)
        items: list[_Node] = []
        if index < len(raw) and raw[index] == "]":
            return _Node("array", None, start, index + 1, ()), index + 1
        while True:
            value, index = _parse_value(raw, index)
            items.append(value)
            index = _skip_ws(raw, index)
            if index < len(raw) and raw[index] == ",":
                index += 1
                continue
            if index < len(raw) and raw[index] == "]":
                return _Node("array", None, start, index + 1,
                             tuple(items)), index + 1
            raise ValueError("expected ',' or ']' in JSON array")
    start = index
    while index < len(raw) and raw[index] not in ",]} \t\r\n":
        index += 1
    token = raw[start:index]
    if token in ("true", "false", "null") or _NUMBER.match(token):
        return _Node("literal", token, start, index), index
    raise ValueError("unsupported JSON value")


def _object_value(node: _Node, key: str) -> _Node | None:
    if node.kind != "object":
        return None
    for name, value in node.items:
        if name == key:
            return value
    return None


def _target_edits(
    text: str,
    src_old: str,
    src_new: str,
    entries: list[MapEntry],
) -> list[tuple[int, int, str]]:
    """(start, end, new target) for each Markdown link target that moves."""
    edits: list[tuple[int, int, str]] = []
    fence: str | None = None
    offset = 0
    for raw_line in text.splitlines(keepends=True):
        body, _ending = _split_ending(raw_line)
        fence = fence_toggle(fence, body)
        if not fence:
            for _outer_start, _outer_end, start, end in _link_spans(body):
                target = body[start:end]
                rewritten = _rewrite_target(
                    target, src_old, src_new, entries)
                if rewritten != target:
                    edits.append((offset + start, offset + end, rewritten))
        offset += len(raw_line)
    return edits


_ESCAPES = {
    '"': '"', "\\": "\\", "/": "/", "b": "\b", "f": "\f",
    "n": "\n", "r": "\r", "t": "\t",
}


def _string_units(raw: str, start: int, end: int) -> list[tuple[str, int, int]]:
    """(decoded code point, raw start, raw end) per character of a JSON string.

    Works on the raw literal between the quotes, so an escape or a surrogate
    pair keeps its exact source span and every other byte can be left alone.
    """
    units: list[tuple[str, int, int]] = []
    index = start + 1
    limit = end - 1
    while index < limit:
        char = raw[index]
        if char != "\\":
            units.append((char, index, index + 1))
            index += 1
            continue
        kind = raw[index + 1]
        if kind in _ESCAPES:
            units.append((_ESCAPES[kind], index, index + 2))
            index += 2
            continue
        if kind == "u":
            code = int(raw[index + 2:index + 6], 16)
            stop = index + 6
            if 0xD800 <= code <= 0xDBFF and raw[stop:stop + 2] == "\\u":
                low = int(raw[stop + 2:stop + 6], 16)
                if 0xDC00 <= low <= 0xDFFF:
                    code = 0x10000 + ((code - 0xD800) << 10) + (low - 0xDC00)
                    stop += 6
            units.append((chr(code), index, stop))
            index = stop
            continue
        raise ValueError("invalid JSON escape in a notebook string")
    return units


def rewrite_notebook(
    raw: str,
    src_old: str,
    src_new: str,
    entries: list[MapEntry],
) -> str:
    """Rewrite only Markdown-cell link targets in a notebook's JSON text.

    The JSON text is parsed for structure, then each changed target replaces
    its own bytes inside the original escaped string literal. Every other
    byte - including `\\uXXXX` escapes and surrogate pairs - is preserved, and
    an untouched notebook returns byte-identical.
    """
    try:
        root, _end = _parse_value(raw, 0)
    except (IndexError, ValueError) as exc:
        raise ValueError("notebook is not valid JSON") from exc
    cells = _object_value(root, "cells")
    if cells is None or cells.kind != "array":
        return raw
    raw_edits: list[tuple[int, int, str]] = []
    for cell in cells.items:
        if cell.kind != "object":
            continue
        cell_type = _object_value(cell, "cell_type")
        source = _object_value(cell, "source")
        if cell_type is None or cell_type.value != "markdown" or source is None:
            continue
        if source.kind == "string":
            parts = [source]
        elif source.kind == "array":
            parts = list(source.items)
        else:
            continue
        if not parts or any(part.kind != "string" for part in parts):
            continue
        texts = [part.value for part in parts]
        starts: list[int] = []
        position = 0
        for text in texts:
            starts.append(position)
            position += len(text)
        for start, end, rewritten in _target_edits(
                "".join(texts), src_old, src_new, entries):
            part_index = _element_index(starts, texts, start, end)
            node = parts[part_index]
            units = _string_units(raw, node.start, node.end)
            if "".join(unit[0] for unit in units) != node.value:
                raise ValueError(
                    "notebook string does not decode as parsed")
            relative = start - starts[part_index]
            last = end - starts[part_index] - 1
            escaped = json.dumps(rewritten, ensure_ascii=False)[1:-1]
            raw_edits.append((units[relative][1], units[last][2], escaped))
    for start, end, literal in sorted(raw_edits, reverse=True):
        raw = raw[:start] + literal + raw[end:]
    return raw


def _element_index(starts: list[int], texts: list[str], start: int, end: int) -> int:
    """Index of the source element that contains an edit, or raise."""
    for index, text in enumerate(texts):
        if starts[index] <= start and end <= starts[index] + len(text):
            return index
    raise ValueError("notebook link target spans source elements")


def _decode(path: Path) -> tuple[str, bool] | None:
    try:
        data = path.read_bytes()
    except OSError:
        return None
    if b"\0" in data:
        return None
    bom = data.startswith(b"\xef\xbb\xbf")
    try:
        text = (data[3:] if bom else data).decode("utf-8")
    except UnicodeDecodeError:
        return None
    return text, bom


def _encode(text: str, bom: bool) -> bytes:
    data = text.encode("utf-8")
    return b"\xef\xbb\xbf" + data if bom else data


def _tracked_files(root: Path) -> list[str]:
    proc = subprocess.run(
        ["git", "ls-files", "-z"], cwd=str(root), check=True,
        capture_output=True,
    )
    return [
        rel for rel in proc.stdout.decode("utf-8", errors="replace").split("\0")
        if rel
    ]


def _is_skipped(rel: str) -> bool:
    name = rel.rsplit("/", 1)[-1]
    return name in _SKIP_NAMES or rel.endswith(_SKIP_SUFFIXES)


def _changed_lines(before: str, after: str) -> int:
    old = before.splitlines(keepends=True)
    new = after.splitlines(keepends=True)
    if len(old) != len(new):
        return max(len(old), len(new))
    return sum(1 for left, right in zip(old, new) if left != right)


def _rewrite_text(
    rel: str,
    text: str,
    src_old: str,
    src_new: str,
    entries: list[MapEntry],
) -> str:
    suffix = Path(rel).suffix.lower()
    if suffix == ".ipynb":
        return rewrite_notebook(text, src_old, src_new, entries)
    if suffix in (".md", ".markdown"):
        return rewrite_markdown(
            text, src_old, src_new, entries, _under_archive(rel))
    if _under_archive(rel):
        return text
    return rewrite_literals(text, entries)


def _skip_paths(root: Path) -> set[Path]:
    return {
        (root / PATH_MAP_REL).resolve(),
        (root / ARCHIVE_INDEX).resolve(),
    }


def _staged_renames(root: Path) -> list[tuple[str, str]]:
    """(old, new) pairs git has staged as renames, from the index.

    Rename detection is bounded by git's `diff.renameLimit`, so the call sets
    a high explicit limit; without it a large migration would silently drop
    recovery evidence.
    """
    proc = subprocess.run(
        ["git", "-c", "diff.renameLimit=100000", "diff", "--cached",
         "--name-status", "-M", "-z"],
        cwd=str(root), check=True, capture_output=True,
    )
    tokens = [
        token for token in proc.stdout.decode("utf-8", errors="replace")
        .split("\0") if token
    ]
    pairs: list[tuple[str, str]] = []
    index = 0
    while index < len(tokens):
        status = tokens[index]
        index += 1
        if status[:1] in ("R", "C"):
            if index + 1 < len(tokens):
                old, new = tokens[index], tokens[index + 1]
                index += 2
                if status.startswith("R"):
                    pairs.append((old, new))
        else:
            index += 1
    return pairs


def _staged_deletions(root: Path) -> set[str]:
    """Paths git has staged as deleted, from the index."""
    proc = subprocess.run(
        ["git", "-c", "diff.renameLimit=100000", "diff", "--cached",
         "--name-status", "-z"],
        cwd=str(root), check=True, capture_output=True,
    )
    tokens = [
        token for token in proc.stdout.decode("utf-8", errors="replace")
        .split("\0") if token
    ]
    deleted: set[str] = set()
    index = 0
    while index < len(tokens):
        status = tokens[index]
        index += 1
        if status[:1] in ("R", "C"):
            index += 2
            continue
        if index < len(tokens):
            if status.startswith("D"):
                deleted.add(tokens[index])
            index += 1
    return deleted


def _unstaged_paths(root: Path) -> set[str]:
    """Paths whose working-tree content differs from the index."""
    proc = subprocess.run(
        ["git", "diff", "--name-only", "-z"], cwd=str(root), check=True,
        capture_output=True,
    )
    return {
        token for token in proc.stdout.decode("utf-8", errors="replace")
        .split("\0") if token
    }


def _intended_reverse(root: Path) -> dict[str, str]:
    """Destination-to-source evidence from git, never from the move plan.

    A staged rename whose working-tree file still matches the index is a move
    this tool made before its rewrites ran, so its links resolve from the old
    path. A renamed file already wearing an unstaged change has had its
    rewrites written and is left alone. A planned move is not evidence: its
    source is read at the old tracked path, so `src_old` already falls out of
    that path, and seeding the destination would make a file that legitimately
    sits there look like it came from the source.
    """
    pending = _unstaged_paths(root)
    return {
        new: old for old, new in _staged_renames(root) if new not in pending
    }


def _unstaged_move_hints(
    root: Path,
    entries: list[MapEntry],
    tracked: set[str],
) -> list[str]:
    """Destinations an unstaged move left untracked, with their source gone.

    A filesystem move (`Move-Item`, `os.rename`) leaves the deletion in the
    index and the destination untracked, so the source can be tracked while
    absent from the working tree. The tool never rewrites an untracked file;
    the hint names the one action that would let a re-run recover its links.
    A directory row needs a source-side counterpart, so an untracked file that
    already lived in the destination directory is not mistaken for a move.
    """
    deleted = _staged_deletions(root)
    hints: set[str] = set()
    for entry in entries:
        if entry.kind != "move":
            continue
        if entry.old.endswith("/"):
            base = root / entry.new
            if not base.is_dir():
                continue
            for path in base.rglob("*"):
                if not path.is_file():
                    continue
                rel = path.relative_to(root).as_posix()
                old = entry.old + path.relative_to(base).as_posix()
                if rel in tracked:
                    continue
                counterpart = old in tracked and not (root / old).exists()
                if counterpart or (old not in tracked and old in deleted):
                    hints.add(rel)
        else:
            if entry.new in tracked or not (root / entry.new).is_file():
                continue
            if entry.old not in tracked or not (root / entry.old).is_file():
                hints.add(entry.new)
    return sorted(hints)


def _rewrites(
    root: Path,
    entries: list[MapEntry],
    map_file: Path,
    reverse: dict[str, str],
    sources: set[str],
    destinations: set[str],
    tracked: set[str],
) -> tuple[list[tuple[str, str, int, str, bool]], list[str]]:
    """In-memory rewrites keyed by destination, plus per-file errors.

    A tracked file's own destination comes from `move` rows only; `legacy` and
    `removed` rows move link targets and literals, never a tracked file. A
    tracked file parked at a planned move's destination is skipped: the move
    replaces its bytes with the source's.
    """
    move_entries = [entry for entry in entries if entry.kind == "move"]
    skip = _skip_paths(root)
    skip.add(map_file.resolve())
    found: dict[str, tuple[str, str, int, str, bool]] = {}
    errors: list[str] = []
    for rel in sorted(tracked):
        if rel in destinations and rel not in sources:
            continue
        path = root / rel
        if path.resolve() in skip or _is_skipped(rel):
            continue
        decoded = _decode(path)
        if decoded is None:
            continue
        text, bom = decoded
        dest = map_path(rel, move_entries) or rel
        src_old = reverse.get(rel, rel)
        try:
            rewritten = _rewrite_text(dest, text, src_old, dest, entries)
        except ValueError as exc:
            errors.append(f"cannot rewrite {rel}: {exc}")
            continue
        if rewritten == text:
            continue
        found[dest] = (dest, dest, _changed_lines(text, rewritten),
                       rewritten, bom)
    return list(found.values()), errors


def _report_rewrites(results: list[tuple[str, str, int, str, bool]]) -> None:
    for display, _dest, count, _text, _bom in results:
        print(f"REWRITE {display}: {count} line(s)")


def _write_rewrites(
    root: Path,
    results: list[tuple[str, str, int, str, bool]],
) -> bool:
    for _display, dest, _count, text, bom in results:
        path = root / dest
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(_encode(text, bom))
        except OSError as exc:
            print(f"ERROR write {dest}: {exc}")
            return False
    return True


def _map_errors(
    root: Path,
    entries: list[MapEntry],
    tracked: set[str],
) -> list[str]:
    """Map-shape errors: duplicates, directory markers, live legacy sources.

    A `legacy` row is rewrite evidence for a path that no longer exists; a
    still-tracked or still-present old path would give a tracked file a second
    write target, so it is rejected before any move.
    """
    errors: list[str] = []
    seen: dict[str, int] = {}
    for number, entry in enumerate(entries, start=1):
        if entry.kind == "removed":
            continue
        if entry.old in seen:
            errors.append(
                f"duplicate map source {entry.old} "
                f"(entries {seen[entry.old]} and {number})")
        else:
            seen[entry.old] = number
        if entry.old.endswith("/") != entry.new.endswith("/"):
            errors.append(
                f"directory marker mismatch for {entry.old} -> {entry.new}")
        if entry.kind == "legacy":
            if entry.old.endswith("/"):
                if any(rel.startswith(entry.old) for rel in tracked):
                    errors.append(f"legacy source still exists: {entry.old}")
            elif entry.old in tracked or (root / entry.old).exists():
                errors.append(f"legacy source still exists: {entry.old}")
    return errors


def _plan(
    root: Path,
    entries: list[MapEntry],
    tracked: set[str],
) -> tuple[list[tuple[str, str, bool]], list[str]]:
    moves: list[tuple[str, str, bool]] = []
    errors: list[str] = []
    for entry in entries:
        if entry.kind != "move":
            continue
        if entry.old.endswith("/"):
            source = root / entry.old
            destination = root / entry.new
            if not source.is_dir():
                if not destination.is_dir():
                    errors.append(f"missing move source {entry.old}")
                continue
            if destination.exists() and not destination.is_dir():
                errors.append(f"move destination is a file: {entry.new}")
                continue
            for path in sorted(source.rglob("*")):
                if not path.is_file():
                    continue
                suffix = path.relative_to(source).as_posix()
                old, new = entry.old + suffix, entry.new + suffix
                moves.append((old, new, (root / new).exists()))
        else:
            destination = root / entry.new
            if destination.is_dir():
                errors.append(
                    f"move destination is a directory: {entry.new}")
                continue
            if not (root / entry.old).is_file():
                if not destination.is_file():
                    errors.append(f"missing move source {entry.old}")
                continue
            moves.append((entry.old, entry.new, destination.exists()))
    owners: dict[str, str] = {}
    for old, new, _overwrite in moves:
        if old in owners:
            errors.append(
                f"overlapping move source {old}: {owners[old]} and {new}")
        else:
            owners[old] = new
    destinations: dict[str, str] = {}
    for old, new, _overwrite in moves:
        if new in destinations and destinations[new] != old:
            errors.append(
                f"destination collision {new}: {destinations[new]} and {old}")
        destinations[new] = old
    sources = {old for old, _new, _overwrite in moves}
    for old, new, _overwrite in moves:
        if new in sources and new != old:
            errors.append(f"move chain through {new}")
    for old, _new, _overwrite in moves:
        if old not in tracked:
            errors.append(f"move source is not tracked by git: {old}")
    return moves, errors


def _apply_moves(root: Path, moves: list[tuple[str, str, bool]]) -> bool:
    """Move every planned file, or report the failing row and stop."""
    for old, new, _overwrite in moves:
        try:
            (root / new).parent.mkdir(parents=True, exist_ok=True)
            subprocess.run(
                ["git", "mv", "-f", old, new], cwd=str(root), check=True,
                capture_output=True, text=True)
        except (OSError, subprocess.CalledProcessError) as exc:
            detail = getattr(exc, "stderr", None) or str(exc)
            print(f"ERROR git mv {old} -> {new}: {detail.strip()}")
            return False
    return True


def _escape_cell(text: str) -> str:
    return text.replace("|", "\\|").replace("\n", " ")


def _title(path: Path) -> str:
    """First real H1: front matter and fenced blocks never supply the title."""
    try:
        text = path.read_text(encoding="utf-8-sig", errors="replace")
    except OSError:
        return ""
    lines = text.splitlines()
    index = 0
    if lines and lines[0].strip() == "---":
        for number in range(1, len(lines)):
            if lines[number].strip() == "---":
                index = number + 1
                break
    fence: str | None = None
    for line in lines[index:]:
        fence = fence_toggle(fence, line)
        if fence:
            continue
        match = _TITLE.match(line)
        if match:
            return _escape_cell(match.group(1))
    return ""


def _sprint(rel: str) -> str:
    match = _SPRINT.search(rel)
    return match.group(0) if match else ""


def _index_rows(root: Path, entries: list[MapEntry]) -> list[tuple[str, ...]]:
    rows: list[tuple[str, ...]] = []
    for entry in entries:
        if entry.kind != "move":
            continue
        if entry.old.endswith("/"):
            base = root / entry.new
            files = sorted(
                (path for path in base.rglob("*") if path.is_file()),
                key=lambda path: path.as_posix(),
            ) if base.is_dir() else []
            if not files:
                rows.append((entry.new, entry.old, _sprint(entry.old),
                             _escape_cell(Path(entry.old.rstrip("/")).name)))
                continue
            for path in files:
                suffix = path.relative_to(base).as_posix()
                archived, original = entry.new + suffix, entry.old + suffix
                rows.append((archived, original,
                             _sprint(original) or _sprint(archived),
                             _title(path) or Path(archived).name))
        else:
            rows.append((entry.new, entry.old,
                         _sprint(entry.old) or _sprint(entry.new),
                         _title(root / entry.new) or Path(entry.new).name))
    return rows


def _render_block(rows: list[tuple[str, ...]], newline: str) -> str:
    lines = [
        BEGIN_MARKER,
        "",
        "| Archived path | Original path | Sprint | Title |",
        "| --- | --- | --- | --- |",
    ]
    lines.extend(
        f"| `{archived}` | `{original}` | {sprint} | {title} |"
        for archived, original, sprint, title in rows
    )
    lines.extend(["", "[Path map](path_map.tsv)", "", END_MARKER])
    return newline.join(lines)


def write_index(root: Path, entries: list[MapEntry]) -> None:
    """Rewrite the generated archive index between its markers.

    A missing index is created with the fixed banner line; an existing file
    keeps its authored text and only the marked block changes.
    """
    path = root / ARCHIVE_INDEX
    rows = _index_rows(root, entries)
    if path.is_file():
        data = path.read_bytes()
        bom = data.startswith(b"\xef\xbb\xbf")
        body = data[3:] if bom else data
        text = body.decode("utf-8", errors="surrogateescape")
        begin = text.find(BEGIN_MARKER)
        end = text.find(END_MARKER)
        if begin < 0 or end < begin:
            raise ValueError(f"{ARCHIVE_INDEX} lacks the index markers")
        newline = "\r\n" if b"\r\n" in body else "\n"
        updated = (text[:begin]
                   + _render_block(rows, newline)
                   + text[end + len(END_MARKER):])
        encoded = updated.encode("utf-8", errors="surrogateescape")
        written = b"\xef\xbb\xbf" + encoded if bom else encoded
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        written = (BANNER + "\n\n" + _render_block(rows, "\n") + "\n").encode()
    if not path.is_file() or path.read_bytes() != written:
        path.write_bytes(written)


def _index_error(root: Path) -> str | None:
    """None when the index may be generated, else the reason it may not."""
    path = root / ARCHIVE_INDEX
    if not path.is_file():
        return None
    data = path.read_bytes()
    body = data[3:] if data.startswith(b"\xef\xbb\xbf") else data
    text = body.decode("utf-8", errors="replace")
    begin = text.find(BEGIN_MARKER)
    end = text.find(END_MARKER)
    if begin < 0 or end < begin:
        return f"{ARCHIVE_INDEX} lacks the index markers"
    return None


def _prune_empty_sources(root: Path, moves: list[tuple[str, str, bool]]) -> list[str]:
    """Remove source directories the moves left empty, deepest first.

    Only directories strictly inside the repository are considered; a
    directory that still holds any file (moved, untracked or otherwise) is
    kept. Returns the project-relative directories removed.
    """
    candidates: set[str] = set()
    for old, _new, _overwrite in moves:
        parent = posixpath.dirname(old)
        while parent:
            candidates.add(parent)
            parent = posixpath.dirname(parent)
    root_resolved = root.resolve()
    removed: list[str] = []
    for rel in sorted(candidates, key=lambda item: item.count("/"), reverse=True):
        path = root / rel
        try:
            resolved = path.resolve()
        except OSError:
            continue
        if resolved == root_resolved or root_resolved not in resolved.parents:
            continue
        if ".git" in resolved.parts:
            continue
        try:
            if path.is_dir() and not any(path.iterdir()):
                path.rmdir()
                removed.append(rel)
        except OSError:
            continue
    return removed


def run(
    root: Path,
    map_path: Path,
    *,
    apply: bool = False,
    write_index_flag: bool = False,
) -> int:
    """Validate the map, report the plan, then move and rewrite when applying."""
    map_path = Path(map_path)
    try:
        entries = parse_path_map(map_path.read_text(encoding="utf-8-sig"), str(map_path))
    except OSError as exc:
        print(f"move paths: cannot read {map_path}: {exc}")
        return 2
    except ValueError as exc:
        print(f"move paths: {exc}")
        return 2
    tracked = set(_tracked_files(root))
    moves, plan_errors = _plan(root, entries, tracked)
    errors = _map_errors(root, entries, tracked) + plan_errors
    results: list[tuple[str, str, int, str, bool]] = []
    if not errors:
        reverse = _intended_reverse(root)
        sources = {old for old, _new, _overwrite in moves}
        destinations = {new for _old, new, _overwrite in moves}
        results, rewrite_errors = _rewrites(
            root, entries, map_path, reverse, sources, destinations, tracked)
        errors += rewrite_errors
        if write_index_flag:
            index_error = _index_error(root)
            if index_error:
                errors.append(index_error)
    if errors:
        for error in errors:
            print(f"ERROR {error}")
        print("move paths: plan invalid, nothing changed")
        return 1
    for hint in _unstaged_move_hints(root, entries, tracked):
        print(f"HINT unstaged move evidence: {hint} "
              "(git add it to let a re-run recover its links)")
    for old, new, overwrite in moves:
        suffix = " (overwrites destination)" if overwrite else ""
        print(f"MOVE {old} -> {new}{suffix}")
    _report_rewrites(results)
    if apply:
        if not _apply_moves(root, moves):
            return 1
        for rel in _prune_empty_sources(root, moves):
            print(f"RMDIR {rel}")
        if not _write_rewrites(root, results):
            print(INCOMPLETE)
            return 1
        if write_index_flag:
            try:
                write_index(root, entries)
            except (OSError, ValueError) as exc:
                print(f"ERROR write {ARCHIVE_INDEX}: {exc}")
                print(INCOMPLETE)
                return 1
            print(f"WROTE {ARCHIVE_INDEX}")
    elif write_index_flag:
        print(f"WOULD WRITE {ARCHIVE_INDEX}")
    state = "applied" if apply else "dry run"
    print(f"move paths: {len(moves)} move(s), "
          f"{len(results)} file(s) rewritten ({state})")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Move files from a path map and rewrite references.")
    parser.add_argument("--map", required=True, help="path-map TSV file")
    parser.add_argument("--apply", action="store_true",
                        help="move and rewrite; default is a dry run")
    parser.add_argument("--write-index", action="store_true",
                        help=f"regenerate {ARCHIVE_INDEX}'s index block")
    args = parser.parse_args(argv)
    if _CONFIG_ERROR is not None:
        print(f"move paths: {_CONFIG_ERROR}")
        return 2

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    map_path = Path(args.map)
    if not map_path.is_absolute():
        map_path = Path.cwd() / map_path
    try:
        return _run_main(args, map_path)
    except (OSError, subprocess.CalledProcessError) as exc:
        print(f"move paths: git work tree required ({exc})")
        return 2


def _run_main(args: argparse.Namespace, map_path: Path) -> int:
    return run(
        PROJECT_ROOT,
        map_path,
        apply=args.apply,
        write_index_flag=args.write_index,
    )


if __name__ == "__main__":
    sys.exit(main())
