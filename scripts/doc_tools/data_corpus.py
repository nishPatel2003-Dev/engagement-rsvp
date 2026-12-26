"""Data-corpus structural checks: registry membership and row guide.

Membership: every markdown file in `<docs>/data/` except the registry itself
must be the target of at least one markdown link from `data_sources.md` —
the registry is the corpus root entry point, so a file nothing links from
the registry is drift. Row guide: registry table rows beyond the row guide
bytes warn (`[doc_check] data_corpus_row_guide`, default 400), so the index cannot regrow into a fact dump (per-source facts
live in the owning child doc). Both checks are structural: sprint and
brief state are never read, so nothing can silence them.
"""

from __future__ import annotations

import posixpath
import re
from pathlib import Path

from doc_tools.config import layout, load
from doc_tools.findings import Finding
from doc_tools.links import extract_links

REGISTRY_NAME = "data_sources.md"
DEFAULT_ROW_GUIDE = 400

_SEPARATOR = re.compile(r"^\|[\s:|-]+\|?\s*$")


def _registry_link_rels(text: str, corpus_dir: str) -> set[str]:
    """POSIX rels of every link target the registry text names."""
    rels: set[str] = set()
    for _line_no, target in extract_links(text):
        file_part = target.split("#", 1)[0]
        if not file_part:
            continue
        rels.add(posixpath.normpath(posixpath.join(corpus_dir, file_part)))
    return rels


def check_data_corpus(root: Path) -> list[Finding]:
    """Membership FAILs for corpus files no registry link names; row WARNs."""
    corpus_dir = f"{layout(root).docs}/data"
    corpus = root / corpus_dir
    if not corpus.is_dir():
        return [Finding("INFO", corpus_dir, "corpus absent; data checks skipped")]
    registry = corpus / REGISTRY_NAME
    if not registry.is_file():
        return [Finding(
            "FAIL", f"{corpus_dir}/{REGISTRY_NAME}",
            "registry absent from the corpus")]

    text = registry.read_text(encoding="utf-8", errors="replace")
    findings: list[Finding] = []

    linked = _registry_link_rels(text, corpus_dir)
    for path in sorted(corpus.glob("*.md")):
        if path.name == REGISTRY_NAME:
            continue
        rel = path.relative_to(root).as_posix()
        if rel not in linked:
            findings.append(Finding(
                "FAIL", rel, f"not referenced from {REGISTRY_NAME}"))

    row_guide = int(load(root).get("doc_check", {}).get(
        "data_corpus_row_guide", DEFAULT_ROW_GUIDE))
    oversize = sum(
        1 for line in text.splitlines()
        if line.strip().startswith("|")
        and not _SEPARATOR.match(line.strip())
        and len(line.encode("utf-8")) > row_guide
    )
    if oversize:
        findings.append(Finding(
            "WARN", f"{corpus_dir}/{REGISTRY_NAME}",
            f"{oversize} registry rows exceed the {row_guide}-byte row guide"))
    return findings
