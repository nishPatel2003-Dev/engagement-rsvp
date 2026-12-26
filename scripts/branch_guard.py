"""Sprint branch names, the shared-file rule and the pre-push branch guard.

Owner doc: docs/process/branching.md (names, lifecycle, shared-file rule, push
guard). The `factory branch` commands and the CI branch check use this module;
it reads the repo only (git and files) and never writes.

Usage:
    python3 scripts/branch_guard.py pre-push < <git pre-push stdin>
    python3 scripts/branch_guard.py check [--branch NAME] [--base REF] [--head REF]

`pre-push` refuses pushes to main while a sprint is open (an unmerged sprint
branch on the remote, read live with `git ls-remote`; between sprints main pushes freely), and pushes to sprint and day branches
unless the `FACTORY_BRANCH_PUSH=1` marker that `factory branch` sets is present
(convention strength: `git push --no-verify` bypasses any hook). `check` applies
the shared-file rule to a person branch's diff against its day branch; for any
other branch it prints a notice and exits 0.
"""

from __future__ import annotations

import argparse
import fnmatch
import os
import re
import subprocess
import sys
from pathlib import Path

PUSH_MARKER = "FACTORY_BRANCH_PUSH"
MAIN = "main"
_HANDLE = r"[a-z0-9](?:[a-z0-9._-]*[a-z0-9_])?"
SPRINT_RE = re.compile(r"^sprint-(\d{2,})-(\d{4}-\d{2}-\d{2})$")
DAY_RE = re.compile(r"^sprint-(\d{2,})-day-(\d{2})$")
PERSON_RE = re.compile(rf"^sprint-(\d{{2,}})-day-(\d{{2}})-({_HANDLE})$")
_SPRINT_DIR = re.compile(r"^sprint(\d+)$")
_STATUS = re.compile(r"^>?\s*\*\*Status:\*\*\s*(.*)$", re.IGNORECASE)
_CHECKBOX = re.compile(r"^(\s*[-*+]\s+\[)([ xX])(\].*)$")
_HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
_TASK_LINE = re.compile(r"^\s*[-*+]\s+[^|\n]+\|\s*([^|\n]+?)\s*\|\s*\[[^\]\n]*\]\(#([^)\s]+)\)")


# ---------------------------------------------------------------- names

def norm_handle(handle: str) -> str:
    return handle.strip().strip("`").lstrip("@").strip().lower()


def sprint_name(nn: int, first_day: str) -> str:
    return f"sprint-{nn:02d}-{first_day}"


def day_name(nn: int, dd: int) -> str:
    return f"sprint-{nn:02d}-day-{dd:02d}"


def person_name(nn: int, dd: int, handle: str) -> str:
    return f"{day_name(nn, dd)}-{norm_handle(handle)}"


def kind(name: str) -> tuple[str | None, int | None, int | None, str | None]:
    """(kind, sprint number, day number, handle) of a branch name; kind None for any other branch."""
    m = SPRINT_RE.match(name)
    if m:
        return ("sprint", int(m[1]), None, None)
    m = DAY_RE.match(name)
    if m:
        return ("day", int(m[1]), int(m[2]), None)
    m = PERSON_RE.match(name)
    if m:
        return ("person", int(m[1]), int(m[2]), m[3])
    return (None, None, None, None)


# ---------------------------------------------------------------- sprint docs

def brief_status(text: str) -> str:
    for line in text.splitlines():
        m = _STATUS.match(line.strip())
        if m:
            return m.group(1).strip()
    return ""


def is_draft(status: str) -> bool:
    return status.lstrip("(* ").lower().startswith("draft")


def is_closed(status: str) -> bool:
    return bool(re.match(r"^[(\s]*closed\b", status, re.IGNORECASE))


def sprint_dirs(root: Path, docs: str) -> list[tuple[int, Path]]:
    base = root / docs
    if not base.is_dir():
        return []
    return sorted((int(m[1]), p) for p in base.iterdir() if p.is_dir() and (m := _SPRINT_DIR.match(p.name)))


def next_sprint_number(root: Path, docs: str, archive: str, branches: list[str]) -> int:
    """One more than every used sprint number: sprint dirs whose brief is not Draft, archived
    sprint dirs and sprint/day/person branches. A Draft brief's number is reused."""
    used = [0]
    for n, path in sprint_dirs(root, docs):
        brief = path / f"{path.name}_brief.md"
        text = brief.read_text(encoding="utf-8", errors="replace") if brief.is_file() else ""
        if not is_draft(brief_status(text)):
            used.append(n)
    used += [n for n, _ in sprint_dirs(root, f"{archive}/sprints")]
    used += [k[1] for k in map(kind, branches) if k[0]]
    return max(used) + 1


def _cells(line: str) -> list[str]:
    return [c.strip() for c in line.strip().strip("|").split("|")]


def day_hours(brief_text: str, dd: int) -> list[tuple[str, float]] | None:
    """(handle, hours) with hours > 0 on day ``dd`` from the brief's ``## Sprint Team`` table;
    None when the table or the ``Day dd`` column is missing; ValueError on a non-numeric cell."""
    lines = brief_text.splitlines()
    try:
        start = next(i for i, l in enumerate(lines) if re.match(r"^##\s+Sprint Team\s*$", l.strip()))
    except StopIteration:
        return None
    header: list[str] | None = None
    out: list[tuple[str, float]] = []
    for line in lines[start + 1:]:
        s = line.strip()
        if s.startswith("## "):
            break
        if not s.startswith("|"):
            if header is not None and s:
                break
            continue
        if re.match(r"^\|[\s:|-]*-[\s:|-]*\|?$", s):
            continue
        cells = _cells(s)
        if header is None:
            header = [c.lower().replace(" ", "") for c in cells]
            if f"day{dd}" not in header:
                return None
            col = header.index(f"day{dd}")
            continue
        if len(cells) <= col:
            continue
        handle = norm_handle(cells[1]) if len(cells) > 1 else ""
        if not re.fullmatch(_HANDLE, handle):
            continue  # an unfilled placeholder row
        try:
            hours = float(cells[col])
        except ValueError:
            raise ValueError(f"Sprint Team hours for {handle} on Day {dd} is {cells[col]!r}, not a number "
                             "(use 0 for a day off)") from None
        if hours > 0:
            out.append((handle, hours))
    return None if header is None else out


def integration_owner(plan_text: str) -> str:
    m = re.search(r"^\s*Integration owner:\s*`?@?([A-Za-z0-9][A-Za-z0-9._-]*)", plan_text, re.M)
    return norm_handle(m[1]) if m else ""


# ---------------------------------------------------------------- shared-file rule

def anchor(heading: str) -> str:
    text = heading.strip().lower()
    text = re.sub(r"[^\w\- ]", "", text)
    return text.replace(" ", "-")


def task_owners(plan_text: str, names: dict[str, str]) -> dict[str, str]:
    """Day Card task lines ``- <ID> | <owner> | [<heading>](#<anchor>)`` → {anchor: handle};
    an owner cell holding a contributor name resolves through ``names`` (lowercase name → handle)."""
    owners: dict[str, str] = {}
    in_card = False
    for line in plan_text.splitlines():
        h = _HEADING.match(line)
        if h:
            in_card = len(h[1]) == 2 and h[2].strip().lower() == "day card"
            continue
        m = _TASK_LINE.match(line) if in_card else None
        if m:
            who = m[1].strip()
            owners[m[2].lower()] = names.get(who.lower(), norm_handle(who))
    return owners


def checkbox_owners(plan_text: str, names: dict[str, str]) -> dict[int, str | None]:
    """{line index: owner handle or None} for every checkbox line. A checkbox belongs to the
    nearest task heading above it (deeper sub-headings stay inside the task); a heading at
    the task's level or higher that is not a task heading ends it."""
    owners = task_owners(plan_text, names)
    out: dict[int, str | None] = {}
    current: tuple[str, int] | None = None
    for i, line in enumerate(plan_text.splitlines()):
        h = _HEADING.match(line)
        if h:
            level, slug = len(h[1]), anchor(h[2])
            if slug in owners:
                current = (owners[slug], level)
            elif current is not None and level <= current[1]:
                current = None
            continue
        if _CHECKBOX.match(line):
            out[i] = current[0] if current else None
    return out


_FILES = re.compile(r"^\s*(?:[-*+]\s+)?\**Files\**\s*:?\**\s*:?")
_BULLET = re.compile(r"^\s*[-*+]\s+")
_SPAN = re.compile(r"`([^`\n]+)`")


def task_files(plan_text: str, names: dict[str, str]) -> dict[str, set[str]]:
    """{owner handle: path patterns} from each owned task's ``Files:`` list: code spans on the
    ``Files:`` line and on the bullet lines right under it (a ``:12-30`` line suffix is dropped)."""
    owners = task_owners(plan_text, names)
    out: dict[str, set[str]] = {}
    current: tuple[str, int] | None = None
    collecting = False
    for line in plan_text.splitlines():
        h = _HEADING.match(line)
        if h:
            collecting = False
            level, slug = len(h[1]), anchor(h[2])
            if slug in owners:
                current = (owners[slug], level)
            elif current is not None and level <= current[1]:
                current = None
            continue
        if current is None:
            continue
        if _FILES.match(line):
            collecting = True
        elif not (collecting and _BULLET.match(line)):
            collecting = False
            continue
        for span in _SPAN.findall(line):
            path = re.sub(r":\d[\d,-]*$", "", span.strip())
            path = path[2:] if path.startswith("./") else path
            if path:
                out.setdefault(current[0], set()).add(path)
    return out


def owns_path(path: str, patterns: set[str]) -> bool:
    return any(path == p or fnmatch.fnmatchcase(path, p) or (p.endswith("/") and path.startswith(p))
               for p in patterns)


def plan_violations(old: str | None, new: str | None, person: str, names: dict[str, str]) -> list[str]:
    """Today's plan on a person branch: only checkbox ticks of the person's own tasks may change
    (ownership read from ``old``, the day branch's version)."""
    if old is None or new is None:
        return ["today's plan may not be created or deleted on a person branch"]
    a, b = old.splitlines(), new.splitlines()
    if len(a) != len(b):
        return ["lines added or removed; only tick the checkboxes of your own tasks"]
    owners = checkbox_owners(old, names)
    person = norm_handle(person)
    found = []
    for i, (x, y) in enumerate(zip(a, b)):
        if x == y:
            continue
        mx, my = _CHECKBOX.match(x), _CHECKBOX.match(y)
        if not (mx and my and mx[1] == my[1] and mx[3] == my[3]):
            found.append(f"line {i + 1}: only checkbox ticks may change")
        elif owners.get(i) != person:
            owner = owners.get(i)
            found.append(f"line {i + 1}: checkbox of {owner + chr(39) + 's task' if owner else 'no task'}; "
                         "tick only your own tasks")
    return found


def path_violations(paths: list[str], *, plan_rel: str | set[str], docs: str, backlog: str) -> list[str]:
    """Paths a person branch may not change (the sprint's plans are checked line by line elsewhere)."""
    plans = {plan_rel} if isinstance(plan_rel, str) else set(plan_rel)
    found = []
    for path in paths:
        if path in plans:
            continue
        if path == backlog:
            found.append(f"{path}: the backlog changes only at day close, by the integration owner "
                         "on the day branch; put new findings in your report")
        elif path.startswith(f"{docs}/vision/"):
            found.append(f"{path}: vision docs change only on the day or sprint branch at close")
        elif re.match(rf"^{re.escape(docs)}/sprint\d+/", path):
            found.append(f"{path}: sprint docs (brief, log, designs, other plans) change only on the "
                         "day branch; on a person branch tick your own plan checkboxes only")
    return found


# ---------------------------------------------------------------- git

def _git(root: Path, *args: str) -> subprocess.CompletedProcess:
    env = {**os.environ, "GIT_TERMINAL_PROMPT": "0"}
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True,
                          stdin=subprocess.DEVNULL, env=env, check=False)


def _show(root: Path, rev: str, rel: str) -> str | None:
    proc = _git(root, "show", f"{rev}:{rel}")
    return proc.stdout if proc.returncode == 0 else None


def _layout(root: Path) -> tuple[str, str, dict[str, str]]:
    """(docs dir, backlog path, {lowercase name: handle}) from factory.toml; defaults without it."""
    docs, backlog, names = "docs", "docs/process/backlog.md", {}
    try:
        import tomllib

        cfg = tomllib.loads((root / "factory.toml").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return docs, backlog, names
    lay = cfg.get("layout", {}) if isinstance(cfg.get("layout"), dict) else {}
    docs = str(lay.get("docs", docs)).strip("/")
    backlog = str(lay.get("backlog", backlog)).strip("/")
    for c in cfg.get("team", {}).get("contributors", []) if isinstance(cfg.get("team"), dict) else []:
        if isinstance(c, dict) and c.get("name") and c.get("github"):
            names[str(c["name"]).strip().lower()] = norm_handle(str(c["github"]))
    return docs, backlog, names


def check(root: Path, branch: str, base: str | None = None, head: str = "HEAD") -> tuple[int, list[str]]:
    """(exit code, lines): 0 OK or not a person branch, 1 violations, 2 cannot check."""
    k, nn, dd, handle = kind(branch)
    if k != "person":
        return 0, [f"branch check: {branch} is not a person branch; nothing to check"]
    day = day_name(nn, dd)
    if base is None:  # the remote day branch first: a stale local copy gives false findings
        base = f"origin/{day}" if _git(root, "rev-parse", "--verify", "-q",
                                         f"origin/{day}^{{commit}}").returncode == 0 else day
    mb = _git(root, "merge-base", base, head)
    if mb.returncode:
        return 2, [f"branch check: cannot find the merge base of {base} and {head}: {mb.stderr.strip()}"]
    fork = mb.stdout.strip()
    diff = _git(root, "diff", "--name-only", "--no-renames", fork, head)
    if diff.returncode:
        return 2, [f"branch check: git diff failed: {diff.stderr.strip()}"]
    paths = [p for p in diff.stdout.splitlines() if p]
    docs, backlog, names = _layout(root)
    plan_re = re.compile(rf"^{re.escape(docs)}/sprint{nn:02d}/days/day\d{{2}}_plan\.md$")
    plans = {p for p in paths if plan_re.match(p)}  # today's plan, or an earlier day's (carried work)
    found = path_violations(paths, plan_rel=plans, docs=docs, backlog=backlog)
    for rel in sorted(plans):
        found += [f"{rel}: {v}" for v in plan_violations(_show(root, fork, rel), _show(root, head, rel), handle, names)]
    if found:
        return 1, [f"FAIL branch check {branch} against {base} ({len(found)} problem(s), see "
                   "docs/process/branching.md#shared-file-rule):"] + [f"  {f}" for f in found]
    # Code and tests: WARN (never FAIL) on files outside the Files: lists of your own tasks.
    owned: set[str] = set()
    listing = _git(root, "ls-tree", "--name-only", fork, f"{docs}/sprint{nn:02d}/days/")
    for rel in listing.stdout.splitlines():
        if plan_re.match(rel):
            owned |= task_files(_show(root, fork, rel) or "", names).get(handle, set())
    code = [p for p in paths if not p.startswith(f"{docs}/") and p != backlog]
    stray = [p for p in code if not owns_path(p, owned)]
    lines = [f"OK branch check {branch}: {len(paths)} changed file(s) follow the shared-file rule"]
    lines += [f"WARN {p}: not in the Files: list of any of {handle}'s tasks in the sprint's plans; "
              "check it is yours or agree it with its owner" for p in stray]
    return 0, lines


# ---------------------------------------------------------------- pre-push

def merged_into(root: Path, tip: str, target: str) -> bool:
    """Whether ``tip`` is the merged side (a non-first parent) of a merge commit on ``target``."""
    out = _git(root, "log", "--merges", "--format=%P", target).stdout
    return any(tip in line.split()[1:] for line in out.splitlines())


def open_sprints(root: Path, remote: str = "origin") -> list[str]:
    """Sprint branches on ``remote`` (remote-tracking refs) not yet merged into its main by a merge commit."""
    refs = _git(root, "for-each-ref", "--format=%(refname:short) %(objectname)", f"refs/remotes/{remote}/")
    target = f"{remote}/{MAIN}"
    has_main = _git(root, "rev-parse", "--verify", "-q", f"{target}^{{commit}}").returncode == 0
    out = []
    for line in refs.stdout.splitlines():
        ref, _, sha = line.partition(" ")
        name = ref[len(remote) + 1:]
        if kind(name)[0] == "sprint" and not (has_main and merged_into(root, sha, target)):
            out.append(name)
    return sorted(out)


def open_sprints_live(root: Path, remote: str, url: str | None = None) -> list[str] | None:
    """Open sprint branches on the remote being pushed to, read live with ``git ls-remote``; None when
    ls-remote fails. A sprint is closed only if this clone can prove its tip is the merged side of a
    merge commit reachable from the remote's live main tip; anything unprovable counts as open."""
    try:
        proc = subprocess.run(["git", "-C", str(root), "ls-remote", "--heads", url or remote],
                              capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=30, check=False,
                              env={**os.environ, "GIT_TERMINAL_PROMPT": "0"})
    except (OSError, subprocess.SubprocessError):
        return None
    if proc.returncode:
        return None
    heads = {}
    for line in proc.stdout.splitlines():
        sha, _, ref = line.partition("\t")
        if ref.startswith("refs/heads/"):
            heads[ref[len("refs/heads/"):]] = sha.strip()
    main_tip = heads.get(MAIN)
    known = main_tip and _git(root, "cat-file", "-e", f"{main_tip}^{{commit}}").returncode == 0
    return sorted(name for name, sha in heads.items()
                  if kind(name)[0] == "sprint" and not (known and merged_into(root, sha, main_tip)))


def pre_push_errors(lines: list[str], env: dict, open_sprint: list[str] | None = None) -> list[str]:
    """Refusals for git pre-push lines: main while a sprint is open (``open_sprint`` names the
    unmerged sprint branches), sprint/day branches without the factory marker."""
    found = []
    for line in lines:
        parts = line.split()
        if len(parts) != 4 or not parts[2].startswith("refs/heads/"):
            continue
        name = parts[2][len("refs/heads/"):]
        if name == MAIN:
            if open_sprint:
                found.append(f"push to {MAIN} refused while sprint {', '.join(open_sprint)} is open: main "
                             "changes only through its pull request a human merges at sprint close "
                             "(docs/process/branching.md#push-guard)")
        elif kind(name)[0] in ("sprint", "day") and env.get(PUSH_MARKER) != "1":
            found.append(f"push to {name} refused: sprint and day branches change only through pull "
                         "requests or `factory branch push` (docs/process/branching.md)")
    return found


def main(argv: list[str] | None = None, stdin=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="cmd", required=True)
    pp = sub.add_parser("pre-push", help="read git pre-push stdin; refuse pushes to main (sprint open) and "
                        "sprint/day branches")
    pp.add_argument("remote", nargs="?", default="origin", help="remote name (git passes it to the hook)")
    pp.add_argument("url", nargs="?", help="remote URL (git passes it; read live with ls-remote)")
    chk = sub.add_parser("check", help="shared-file rule on a person branch")
    chk.add_argument("--branch", help="branch name (default: the current branch)")
    chk.add_argument("--base", help="day branch ref (default: the person branch's day branch)")
    chk.add_argument("--head", default="HEAD", help="revision to check (default: HEAD)")
    args = parser.parse_args(argv)
    if args.cmd == "pre-push":
        source = sys.stdin if stdin is None else stdin
        lines = source.read().splitlines()
        targets_main = any(l.split()[2:3] == [f"refs/heads/{MAIN}"] for l in lines)
        open_: list[str] = []
        if targets_main:
            live = open_sprints_live(Path.cwd(), args.remote, args.url)
            if live is None:
                print(f"pre-push: NOTE cannot reach {args.remote} (git ls-remote failed); judging open sprints "
                      "from the last fetch", file=sys.stderr)
                live = open_sprints(Path.cwd(), args.remote)
            open_ = live
        errors = pre_push_errors(lines, dict(os.environ), open_)
        for e in errors:
            print(f"pre-push: {e}", file=sys.stderr)
        return 1 if errors else 0
    root_proc = _git(Path.cwd(), "rev-parse", "--show-toplevel")
    if root_proc.returncode:
        print("branch check: not a git repository", file=sys.stderr)
        return 2
    root = Path(root_proc.stdout.strip())
    branch = args.branch or _git(root, "branch", "--show-current").stdout.strip()
    code, lines = check(root, branch, args.base, args.head)
    print("\n".join(lines), file=sys.stderr if code == 2 else sys.stdout)
    return code


if __name__ == "__main__":
    sys.exit(main())
