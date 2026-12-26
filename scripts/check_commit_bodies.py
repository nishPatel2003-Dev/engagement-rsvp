"""Enforce the repository's rich commit-body rule.

Every commit keeps its subject and carries three labelled body lines:
`Provenance:`, `Rulings:` and `Evidence:` (merge, revert, fixup! and squash!
commits are exempt). An `intake:` commit also carries
`Intake-approved-by: <handle>` naming a lead or approver in factory.toml as
of the commit's parent (a root commit: its own tree), so a commit cannot
promote its own approver. The default range is the local branch's unpushed
commits (`@{upstream}..HEAD`); pass `--base` only for a wider PR/push range, never a
narrower one. `--pre-push` reads git's pre-push hook stdin and checks exactly
the commits being pushed (see `scripts/hooks/pre-push`). `--since` scopes the
check to commits created after the policy start; `--since-from-config` takes it
from `factory.toml` `[commits] since` (empty means no bound), which is what
the pre-push hook passes.

Usage:
    python scripts/check_commit_bodies.py
    python scripts/check_commit_bodies.py --base origin/main \
        --since "YYYY-MM-DD 00:00:00"

Pass a full timestamp for `--since`: git reads a bare date as "now on that
day" and silently excludes earlier commits from the same day.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys

from doc_tools.config import ConfigError, default_root, load

LABELS = ("Provenance:", "Rulings:", "Evidence:")
# A revert is a subject class (single-parent, GitHub preserves the prefix);
# merge exemption reads parentage (a real merge is exempt whatever its
# subject — the "Sync upstream ..." merge proved subject regexes miss).
REVERT_RE = re.compile(r"^revert(?::|\s)", re.IGNORECASE)
FIXUP_RE = re.compile(r"^(fixup!|squash!)")
# An intake commit (subject `intake:`) names the lead/approver who approved its
# intake plan; the handle must hold that role in factory.toml.
INTAKE_RE = re.compile(r"^intake:", re.IGNORECASE)
TRAILER_RE = re.compile(r"^Intake-approved-by:[ \t]*@?([^\s]+)[ \t]*$",
                        re.MULTILINE | re.IGNORECASE)
INTAKE_ROLES = ("lead", "approver")
DEFAULT_MIN_BODY_CHARS = 120


class GitError(RuntimeError):
    """A git command needed for the check failed."""


def _git(*args):
    completed = subprocess.run(
        ["git", *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if completed.returncode != 0:
        raise GitError(completed.stderr.strip() or "git failed")
    return completed.stdout


def _resolve_base(base):
    if base:
        return base
    try:
        return _git("rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{upstream}").strip()
    except GitError:
        try:
            _git("rev-parse", "--verify", "HEAD~1")
            return "HEAD~1"
        except GitError:
            return "HEAD"


def _commit_records(base, head, since):
    rev_args = ["-1", head] if base == head else [f"{base}..{head}"]
    try:
        return _log(rev_args, since)
    except GitError as exc:
        if base == "HEAD~1" and "unknown revision" in str(exc):
            return []
        raise


def _is_commit(sha):
    try:
        _git("cat-file", "-e", f"{sha}^{{commit}}")
    except GitError:
        return False
    return True


def _pre_push_records(lines, since):
    """Collect the commits named by git pre-push stdin lines, de-duplicated."""
    records = {}
    for line in lines:
        parts = line.split()
        if len(parts) != 4:
            continue
        _local_ref, local_sha, _remote_ref, remote_sha = parts
        if set(local_sha) == {"0"}:
            continue
        if set(remote_sha) != {"0"} and _is_commit(remote_sha):
            rev_args = [f"{remote_sha}..{local_sha}"]
        else:
            # New branch, or a remote tip this clone lacks: check what no remote has.
            rev_args = [local_sha, "--not", "--remotes"]
        for record in _log(rev_args, since):
            records.setdefault(record[0], record)
    return list(records.values())


def _log(rev_args, since):
    args = ["log", "--format=%P%x1f%H%x1f%s%x1f%b%x1e"]
    if since:
        args.append(f"--since={since}")
    output = _git(*args, *rev_args)
    records = []
    for chunk in output.split("\x1e"):
        chunk = chunk.strip("\n")
        if not chunk:
            continue
        parts = chunk.split("\x1f")
        if len(parts) < 4:
            continue
        parents = len(parts[0].split())
        records.append((parts[1].strip(), parts[2].strip(), parts[3], parents))
    return records


def approvers_at(sha, parents):
    """Lower-cased lead/approver handles in factory.toml at the commit's parent
    (a root commit: its own tree), or an error string when it cannot be read."""
    import tomllib

    from doc_tools.config import DEFAULTS, _check_types, _merge

    rev = f"{sha}^" if parents else sha
    try:
        text = _git("show", f"{rev}:factory.toml")
    except GitError:
        return f"intake commit: cannot read factory.toml at {rev[:12]} to verify Intake-approved-by"
    try:
        cfg = _merge(DEFAULTS, tomllib.loads(text))
        _check_types(cfg)
    except (tomllib.TOMLDecodeError, ConfigError) as exc:
        return f"intake commit: cannot parse factory.toml at {rev[:12]}: {exc}"
    return {str(c.get("github", "")).lstrip("@").lower()
            for c in cfg["team"]["contributors"] if c.get("role") in INTAKE_ROLES}


def _intake_problem(body, approvers):
    if isinstance(approvers, str):
        return approvers
    handles = TRAILER_RE.findall(body)
    if not handles:
        return "missing Intake-approved-by: <handle> trailer (intake commit)"
    bad = [h for h in handles if h.lower() not in approvers]
    if bad:
        return (f"Intake-approved-by: {', '.join(bad)} is not a lead or approver "
                "in factory.toml [[team.contributors]]")
    return None


def violations(records, *, min_body_chars=DEFAULT_MIN_BODY_CHARS, require_labels=True,
               intake_approvers=approvers_at):
    """Return `(sha, subject, [problem, ...])` for every non-exempt violation.

    Records are `(sha, subject, body, parent_count)`; a commit with more than
    one parent is a real merge and is exempt regardless of its subject. An
    `intake:` commit also needs `Intake-approved-by: <handle>` naming one of
    `intake_approvers(sha, parents)` (a set of lower-cased handles, or an
    error string, which FAILs).
    """
    found = []
    for sha, subject, body, parents in records:
        if parents > 1 or REVERT_RE.match(subject) or FIXUP_RE.match(subject):
            continue
        problems = []
        text = body.strip()
        if len(text) < min_body_chars:
            problems.append(f"body {len(text)} chars < {min_body_chars}")
        if require_labels:
            missing = [label for label in LABELS if label not in text]
            if missing:
                problems.append("missing " + ", ".join(missing))
        if INTAKE_RE.match(subject):
            problem = _intake_problem(body, intake_approvers(sha, parents))
            if problem:
                problems.insert(0, problem)
        if problems:
            found.append((sha, subject, problems))
    return found


def main(argv=None, stdin=None):
    parser = argparse.ArgumentParser(description=__doc__)
    range_group = parser.add_mutually_exclusive_group()
    range_group.add_argument(
        "--base",
        default=None,
        help="exclusive base ref (default: @{upstream}, else HEAD~1, else HEAD)",
    )
    range_group.add_argument(
        "--pre-push",
        action="store_true",
        help="read git pre-push hook lines from stdin and check the pushed commits",
    )
    parser.add_argument("--head", default="HEAD", help="inclusive head ref (default: HEAD)")
    parser.add_argument(
        "--since",
        default=None,
        help='only commits after this date; use a full timestamp, "YYYY-MM-DD HH:MM:SS"',
    )
    parser.add_argument(
        "--since-from-config",
        action="store_true",
        help="read --since from factory.toml [commits] since (empty: no bound)",
    )
    parser.add_argument(
        "--min-body-chars",
        type=int,
        default=DEFAULT_MIN_BODY_CHARS,
        help=f"minimum non-whitespace body length (default {DEFAULT_MIN_BODY_CHARS})",
    )
    parser.add_argument(
        "--no-require-labels",
        action="store_true",
        help="do not require the Provenance/Rulings/Evidence labels",
    )
    args = parser.parse_args(argv)
    if args.since_from_config:
        if args.since:
            parser.error("--since and --since-from-config are mutually exclusive")
        try:
            args.since = load(default_root())["commits"]["since"].strip() or None
        except ConfigError as exc:
            print(f"commit-body check: {exc}", file=sys.stderr)
            return 2

    try:
        if args.pre_push:
            label = "pushed commits"
            source = sys.stdin if stdin is None else stdin
            records = _pre_push_records(source.read().splitlines(), args.since)
        else:
            base = _resolve_base(args.base)
            # A root commit has no parent to range from: the commit itself is
            # checked, and the label names it instead of an empty range.
            label = (f"{args.head} (single commit)" if base == args.head
                     else f"{base}..{args.head}")
            records = _commit_records(base, args.head, args.since)
    except GitError as exc:
        print(f"commit-body check: git error: {exc}", file=sys.stderr)
        return 2
    problems = violations(
        records,
        min_body_chars=args.min_body_chars,
        require_labels=not args.no_require_labels,
    )
    if not records:
        print(f"commit-body check: no commits in range {label}")
        return 0
    if not problems:
        print(f"commit-body check: {len(records)} commit(s) OK ({label})")
        return 0
    print(
        f"commit-body check: {len(problems)} of {len(records)} commit(s) lack a rich body",
        file=sys.stderr,
    )
    for sha, subject, reasons in problems:
        print(f"  {sha[:7]} {subject}", file=sys.stderr)
        for reason in reasons:
            print(f"      {reason}", file=sys.stderr)
    print(
        "required body: Provenance: / Rulings: / Evidence: "
        "(see docs/process/sprint_workflow_templates.md#commits); an intake: "
        "commit also needs Intake-approved-by: <lead or approver handle>",
        file=sys.stderr,
    )
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
