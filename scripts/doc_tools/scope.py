"""Every file the doc check scans: the one list the legacy baseline is built from.

Union of the corpus text files (`layout.tracked_text_files`), the doc files
(`budgets.doc_files`) and the prose check's code files (`prose.code_files`),
so `factory init` and `factory legacy scan` baseline exactly what the checks
can flag. The intake dir (raw bootstrap material) is never a scanned file.
"""

from __future__ import annotations

from pathlib import Path

from doc_tools.budgets import doc_files
from doc_tools.config import layout
from doc_tools.layout import tracked_text_files
from doc_tools.prose import code_files


def scanned_files(root: Path) -> list[str]:
    """Sorted POSIX relpaths of every file a doc check reads."""
    lay = layout(root)
    rels = set(tracked_text_files(root)) | set(code_files(root))
    rels |= {p.relative_to(root).as_posix() for p in doc_files(root)}
    return sorted(
        rel for rel in rels if not (rel == lay.intake or rel.startswith(lay.intake + "/")))
