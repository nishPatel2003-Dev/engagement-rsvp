"""CLI: compact one-line-per-row scan of the backlog (`[layout] backlog`).

Planning and grooming read this instead of opening the whole backlog file.
`--full` prints every cell of the selected rows. Read-only, offline.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from doc_tools.backlog import format_full, format_scan, parse_backlog
from doc_tools.config import ConfigError, default_root, layout


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Compact scan of the backlog.")
    parser.add_argument("--status", default=None, help="keep rows whose Status equals this value")
    parser.add_argument("--id", dest="ids", action="append", default=[], help="keep this B-ID (repeatable)")
    parser.add_argument("--full", action="store_true", help="print every cell, not the scan line")
    parser.add_argument("--path", default=None, help="backlog file to read (default: factory.toml [layout] backlog)")
    args = parser.parse_args(argv)

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    if args.path:
        path = Path(args.path)
    else:
        root = default_root()
        try:
            path = root / layout(root).backlog
        except ConfigError as exc:
            print(f"backlog scan: {exc}")
            return 2
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        print(f"backlog scan: cannot read {path}: {exc}")
        return 2

    rows = parse_backlog(text)
    out = format_full(rows, tuple(args.ids)) if args.full else format_scan(rows, args.status, tuple(args.ids))
    if out:
        print(out)
    if args.ids:
        missing = [i for i in dict.fromkeys(args.ids) if i not in {r.id for r in rows}]
        for i in missing:
            print(f"{i} not found")
        if missing:
            return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
