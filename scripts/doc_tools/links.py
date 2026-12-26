"""Link and anchor resolution check.

Resolves inline links and reference definitions against the heading
anchors of the doc corpus. Read-only; broken links in legacy files report
as INFO, in live files as FAIL. Day design/plan files of the active sprint
are history per the doc-drift current-doc contract, so their links report
INFO too.
"""

from __future__ import annotations

import posixpath
import re
from pathlib import Path

from doc_tools.budgets import active_sprint, doc_files, is_legacy
from doc_tools.config import layout
from doc_tools.findings import Finding

_HEADING = re.compile(r"^(#{1,6})\s+(.+?)\s*#*\s*$")
_EXPLICIT_ANCHOR = re.compile(r'<a\b[^>]*?(?<![\w-])id="([^"]+)"')
_FENCE_OPEN = re.compile(r"^\s*(```|~~~)")
_REF_DEF = re.compile(r"^\s{0,3}\[[^\]]+\]:\s*(<?\S+>?)$")
_INLINE_LINK = re.compile(r"\]\(([^)]+)\)")
_INLINE_CODE = re.compile(r"`[^`]*`")
_SKIP_TARGET = re.compile(r"^(https?|mailto):", re.IGNORECASE)


def fence_toggle(marker: str | None, line: str) -> str | None:
    """Fence state after `line`; a fence closes only on its own marker."""
    m = _FENCE_OPEN.match(line)
    if marker is None:
        return m.group(1) if m else None
    if m and m.group(1) == marker:
        return None
    return marker


def slugify(heading: str) -> str:
    """GitHub-style slug: keep letters, digits, spaces, hyphen, underscore."""
    kept = "".join(
        ch for ch in heading.strip().lower()
        if ch.isalnum() or ch in (" ", "-", "_")
    )
    return kept.replace(" ", "-")


def heading_anchors(text: str) -> set[str]:
    """Heading anchors plus explicit `<a id="...">` targets; dups suffixed."""
    anchors: set[str] = set()
    counts: dict[str, int] = {}
    fence: str | None = None
    for line in text.splitlines():
        fence = fence_toggle(fence, line)
        if fence:
            continue
        anchors.update(_EXPLICIT_ANCHOR.findall(_INLINE_CODE.sub(" ", line)))
        m = _HEADING.match(line)
        if not m:
            continue
        slug = slugify(m.group(2))
        if not slug:
            continue
        seen = counts.get(slug, 0)
        counts[slug] = seen + 1
        anchors.add(slug if seen == 0 else f"{slug}-{seen}")
    return anchors


def extract_links(text: str) -> list[tuple[int, str]]:
    """(line, target) for inline links and reference definitions.

    Skips fenced blocks (backtick or tilde, same-marker close), inline code,
    http(s)/mailto targets and the bare '#' page link.
    """
    results: list[tuple[int, str]] = []
    fence: str | None = None
    for n, line in enumerate(text.splitlines(), start=1):
        fence = fence_toggle(fence, line)
        if fence:
            continue
        clean = _INLINE_CODE.sub(" ", line)
        def_match = _REF_DEF.match(clean)
        if def_match:
            target = def_match.group(1).strip().strip("<>")
            if target and target != "#" and not _SKIP_TARGET.match(target):
                results.append((n, target))
            continue
        for lm in _INLINE_LINK.finditer(clean):
            target = lm.group(1).strip()
            if " " in target:
                target = target.split(" ", 1)[0].strip("<>")
            if not target or target == "#" or _SKIP_TARGET.match(target):
                continue
            results.append((n, target))
    return results


def resolve_target(root: Path, source_rel: str, file_part: str) -> str | None:
    """POSIX rel of the target file, None when missing; directories pass as OK.

    Relative targets resolve against the link's own directory (GitHub style);
    `..` segments are normalised so anchor lookups hit the same keys that
    doc_files() produces. Targets escaping the project root are missing.
    """
    base = source_rel.rsplit("/", 1)[0] if "/" in source_rel else "."
    rel = posixpath.normpath(posixpath.join(base, file_part))
    if rel.startswith("../"):
        return None
    cand = root / rel
    if cand.is_file() or cand.is_dir():
        return rel
    with_md = cand.with_suffix(".md")
    if with_md.is_file():
        return with_md.relative_to(root).as_posix()
    return None


_README_REL = "README.md"
_BLOCK_BEGIN = "<!-- factory:begin readme -->"
_BLOCK_END = "<!-- factory:end readme -->"


def factory_block_lines(text: str) -> set[int]:
    """1-based line numbers inside the factory README block (markers included).

    An adopted README is legacy, but the block the factory appended to it is
    factory content whose links must still resolve.
    """
    lines: set[int] = set()
    inside = False
    for number, line in enumerate(text.splitlines(), start=1):
        if line.strip() == _BLOCK_BEGIN:
            inside = True
        if inside:
            lines.add(number)
        if line.strip() == _BLOCK_END:
            inside = False
    return lines


def check_links(root: Path) -> list[Finding]:
    """One FAIL per broken link or anchor outside legacy files, INFO inside."""
    active = active_sprint(root)
    history_sources = re.compile(
        rf"^{re.escape(layout(root).docs)}/sprint\d+/days/day\d+_(design|plan)\.md$")
    anchors_index: dict[str, set[str]] = {}
    target_index: list[tuple[str, list[tuple[int, str]]]] = []
    for path in doc_files(root):
        rel = path.relative_to(root).as_posix()
        text = path.read_text(encoding="utf-8", errors="replace")
        anchors_index[rel] = heading_anchors(text)
        targets = extract_links(text)
        if targets:
            target_index.append((rel, targets))

    findings: list[Finding] = []
    for rel, targets in target_index:
        legacy = is_legacy(rel, active, root) or bool(history_sources.match(rel))
        block = (
            factory_block_lines((root / rel).read_text(encoding="utf-8", errors="replace"))
            if legacy and rel == _README_REL else set()
        )
        for line_no, target in targets:
            level = "INFO" if legacy and line_no not in block else "FAIL"
            if target.startswith("#"):
                if target[1:] not in anchors_index[rel]:
                    findings.append(
                        Finding(level, rel, f"line {line_no}: missing anchor {target}")
                    )
                continue
            file_part, _, anchor = target.partition("#")
            resolved_rel = resolve_target(root, rel, file_part)
            if resolved_rel is None:
                findings.append(
                    Finding(level, rel, f"line {line_no}: missing file target {target}")
                )
                continue
            resolved_anchors = anchors_index.get(resolved_rel)
            if resolved_anchors is None:
                # Archive Markdown is a link target but outside doc_files; index
                # its anchors on first use so a current doc may link history.
                # Non-Markdown targets have no heading anchors.
                resolved_path = root / resolved_rel
                if resolved_path.is_file() and resolved_path.suffix.lower() in (
                        ".md", ".markdown"):
                    resolved_anchors = heading_anchors(
                        resolved_path.read_text(encoding="utf-8", errors="replace"))
                    anchors_index[resolved_rel] = resolved_anchors
                else:
                    resolved_anchors = set()
            if anchor and anchor not in resolved_anchors:
                findings.append(
                    Finding(
                        level,
                        rel,
                        f"line {line_no}: missing anchor #{anchor} in {resolved_rel}",
                    )
                )
    return findings
