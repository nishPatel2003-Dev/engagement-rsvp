"""Bootstrap a lane worktree by linking shared paths to the primary checkout.

Each repo-relative path in `factory.toml` `[lanes] links` (for example a
dependency directory a lane should not reinstall) is linked from the lane to
the primary checkout's copy: a junction under native
Windows Python via ``_winapi.CreateJunction``, a symlink elsewhere. A real file or directory at
the lane path is refused, never replaced. Teardown removes only the links;
the primary's tree is never touched.

Usage:
    python3 scripts/lane_bootstrap.py setup <lane-dir> [--primary <dir>]
    python3 scripts/lane_bootstrap.py teardown <lane-dir>

Exit codes: 0 success, 1 LaneBootstrapError, 2 usage error.
"""

from __future__ import annotations

import argparse
import contextlib
import os
import posixpath
import subprocess
import sys
from pathlib import Path

from doc_tools.config import ConfigError, load


class LaneBootstrapError(RuntimeError):
    """A lane bootstrap precondition or filesystem check failed."""


def _is_junction(path: Path) -> bool:
    """Junction test that also works on Python 3.11 (no Path.is_junction)."""
    if hasattr(path, "is_junction"):
        return path.is_junction()
    if os.name != "nt":
        return False
    import stat

    try:
        attrs = os.lstat(path).st_file_attributes
    except (OSError, AttributeError):
        return False
    return bool(attrs & stat.FILE_ATTRIBUTE_REPARSE_POINT) and not path.is_symlink()


def _is_link(path: Path) -> bool:
    return _is_junction(path) or path.is_symlink()


def _same_path(first: Path, second: Path) -> bool:
    """True when both paths resolve to the same location (case-folded)."""
    return os.path.normcase(str(Path(first).resolve())) == os.path.normcase(
        str(Path(second).resolve())
    )


def _remove_link_only(link: Path) -> None:
    """Remove a junction or symlink without touching its target."""
    if _is_junction(link):
        os.rmdir(link)
    elif link.is_symlink():
        os.unlink(link)


def _link_target(path: Path) -> Path:
    target = os.readlink(path)
    if os.name == "nt" and target.startswith("\\\\?\\"):
        target = target[4:]
    return Path(target)


def _checked_rel(rel: str) -> str:
    """A repo-relative link path; absolute or escaping paths are refused."""
    norm = posixpath.normpath(rel.replace("\\", "/"))
    if not rel.strip() or norm in (".", "") or norm.startswith("../") or norm == ".." \
            or posixpath.isabs(norm) or (len(norm) > 1 and norm[1] == ":"):
        raise LaneBootstrapError(f"[lanes] links entry {rel!r} must be a repo-relative path")
    return norm


def configured_links(lane: Path) -> list[str]:
    try:
        links = load(lane)["lanes"]["links"]
    except ConfigError as exc:
        raise LaneBootstrapError(str(exc)) from exc
    return [_checked_rel(rel) for rel in links]


def link_path(lane: Path, primary: Path, rel: str) -> str:
    """Link ``<lane>/<rel>`` to ``<primary>/<rel>``."""
    lane, primary = Path(lane), Path(primary)
    if _same_path(lane, primary):
        raise LaneBootstrapError(
            f"{lane} is the primary checkout itself; "
            "a lane links to the primary, never to itself"
        )
    target = primary / rel
    if not target.exists():
        raise LaneBootstrapError(f"primary path not found: {target}")
    lane_link = lane / rel
    if not lane_link.parent.is_dir():
        raise LaneBootstrapError(f"lane parent directory not found: {lane_link.parent}")
    if os.path.lexists(lane_link):
        if _is_link(lane_link):
            if _same_path(_link_target(lane_link), target):
                return "already-linked"
            raise LaneBootstrapError(
                f"{lane_link} already links to {_link_target(lane_link)}, "
                f"not {target}; run teardown first"
            )
        kind = "directory" if lane_link.is_dir() else "file"
        raise LaneBootstrapError(f"{lane_link} is a real {kind}; remove it before linking")
    try:
        if os.name == "nt" and target.is_dir():
            import _winapi

            _winapi.CreateJunction(str(target), str(lane_link))
        else:
            os.symlink(str(target), str(lane_link), target_is_directory=target.is_dir())
    except OSError as exc:
        # A failed create can leave a partial reparse point behind: remove
        # only that link (never recursing into the target), then report.
        if os.path.lexists(lane_link) and _is_link(lane_link):
            with contextlib.suppress(OSError):
                _remove_link_only(lane_link)
        raise LaneBootstrapError(f"could not link {lane_link} to {target}: {exc}") from exc
    return "linked"


def unlink_path(lane: Path, rel: str) -> str:
    """Remove the lane's link at ``rel`` only; never its target."""
    lane_link = Path(lane) / rel
    if not os.path.lexists(lane_link):
        return "absent"
    if _is_link(lane_link):
        _remove_link_only(lane_link)
        return "unlinked"
    kind = "directory" if lane_link.is_dir() else "file"
    raise LaneBootstrapError(f"{lane_link} is a real {kind}; refusing to remove it")


def _git(cwd: Path, *args: str) -> str:
    try:
        completed = subprocess.run(
            ["git", *args],
            cwd=str(cwd),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
    except OSError as exc:
        raise LaneBootstrapError(f"git {' '.join(args)} failed to start in {cwd}: {exc}") from exc
    if completed.returncode != 0:
        raise LaneBootstrapError(
            f"git {' '.join(args)} failed in {cwd}: {completed.stderr.strip()}"
        )
    return completed.stdout.strip()


def primary_for(lane: Path) -> Path:
    """Derive the primary checkout's matching directory from a lane worktree."""
    lane = Path(lane)
    common = Path(_git(lane, "rev-parse", "--git-common-dir"))
    if not common.is_absolute():
        common = lane / common
    common = common.resolve()
    prefix = _git(lane, "rev-parse", "--show-prefix")
    return (common.parent / prefix).resolve()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="lane_bootstrap.py",
        description="Link a lane's [lanes] links paths to the primary checkout.",
    )
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("setup", "teardown"):
        cmd = sub.add_parser(name)
        cmd.add_argument("lane_dir", help="the lane worktree's repo root (holds factory.toml)")
        if name == "setup":
            cmd.add_argument(
                "--primary",
                help="primary checkout's repo root "
                     "(default: derived from the worktree's git common dir)",
            )
    args = parser.parse_args(argv)
    lane = Path(args.lane_dir)
    try:
        links = configured_links(lane)
        if args.command == "teardown":
            try:
                primary = primary_for(lane)
            except LaneBootstrapError:
                primary = None
            if primary is not None and _same_path(lane, primary):
                raise LaneBootstrapError(
                    f"{lane} is the primary checkout itself; refusing to tear down the primary"
                )
            if not links:
                print("teardown: no [lanes] links configured")
            for rel in links:
                print(f"teardown {rel}: {unlink_path(lane, rel)}")
            return 0
        if not links:
            print("setup: no [lanes] links configured; nothing to link")
            return 0
        primary = Path(args.primary) if args.primary else primary_for(lane)
        for rel in links:
            print(f"link {rel}: {link_path(lane, primary, rel)}")
        return 0
    except LaneBootstrapError as exc:
        print(f"lane_bootstrap: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
