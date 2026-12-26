"""One-shot regression gate: built-in steps plus the project steps in factory.toml.

One command, bash only (macOS/Linux; Git Bash or WSL on Windows): `scripts/gate`
runs this file. Each step
streams to its own log in a fresh temp directory, a summary table follows,
and the exit code is the verdict: 0 GREEN, 1 RED (a step failed or the run
aborted), 2 usage or config error, 3 INCOMPLETE (nothing failed but a planned
step or a test was skipped: a skip is never a pass).

    python3 scripts/gate.py [--fast] [--only ID[,ID...]] [--force-fail-step ID]

Battery order: the preflight guards `commit-bodies` and `secrets` (a failure
aborts the run: NOTRUN rows for every remaining planned step, the partial
summary, exit 1), then `doc-check` (deliberately not a guard: a doc failure
has its own close exception and must not stop the run), then the project
steps from `[[gate.steps]]` in factory.toml in file order (enabled modules'
steps are merged there at install time), then `skip-report`.

  --fast                built-ins plus project steps marked `fast = true`;
                        never the day-close battery; not with --only
  --only ID[,ID...]     the named steps in battery order (blank entries ignored);
                        skip-report always joins the selection
  --skip ID[,ID...]     record planned steps SKIP "skipped by request (denied)"
                        without running them (repeatable; e.g. an explicit user
                        denial of write steps): the verdict is at best INCOMPLETE
  --force-fail-step ID  flip one planned step to FAIL to demonstrate the red path

Project step table keys: `name` (the step ID), `run` (a bash command, run as
`bash -c` from the repo root on every OS), `fast` (bool), optional `timeout_seconds` (positive int: the
step's process tree is killed and the step is FAIL "timed out after Ns") and
optional `cache_paths` (see gate_cache.py).
Every step gets `GATE_LOG_DIR` and `GATE_SKIPS_OUT` (this step's skip TSV path)
in its environment; a unittest suite reports its skips by running
`python3 scripts/unittest_skips.py -s <dir>` (it writes to `GATE_SKIPS_OUT`).

skip-report collects every step's test skips: the TSV rows, plus pytest
`SKIPPED [n] <location>: <reason>` lines (run pytest with `-rs`) or, failing
those, the `N skipped` count of its summary line, plus a unittest
`(skipped=N)` count when the step wrote no TSV; with or without `-q`. Under
`-qq` (no summary line once anything passed) the `s` marks of the progress
lines are counted; output recognised as pytest (session header or short
summary) with neither a summary nor progress lines fails closed as "skip
status unknown", which also makes the verdict INCOMPLETE. A skip whose test id
fullmatches an entry in `scripts/gate_skips_allowlist.txt`
(step<TAB>regex<TAB>reason) is reported but accepted; any other skip makes the
step SKIP and the verdict INCOMPLETE.

Checkout: the revision line names the HEAD SHA, dirty path count and primary
or linked worktree (git-dir vs git-common-dir). A linked-worktree run, a
dirty tree, a filtered run or a non-GREEN verdict is never day-close
evidence; the evidence summary `summary.txt` in the log directory records
the line, one row per step, the verdict, `# evidence: yes|no (...)` and
`# corrective: yes|no (...)` (yes for a GREEN `--only` rerun in a clean
primary checkout, not forced). Cleanliness is re-read after the last step: a
step that changed the tree makes the run neither.
Outside a git checkout the line reads unknown and commit-bodies is SKIP.
`GATE_COMMIT_BASE` overrides the commit-body range base (CI sets it); the
policy start comes from factory.toml `[commits] since` (`--since-from-config`).
"""

# No `from __future__ import annotations`: doc_check loads this file with
# spec_from_file_location without registering it in sys.modules, and
# dataclasses then cannot resolve string annotations.
import os
import re
import sys
import time
import traceback
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

import gate_cache
import gate_common

SCRIPTS = Path(__file__).resolve().parent
PREFLIGHT_GUARD_IDS = ("commit-bodies", "secrets")
BUILTIN_HEAD = ("commit-bodies", "secrets", "doc-check")
BUILTIN_TAIL = ("skip-report",)
BATTERY_IDS = BUILTIN_HEAD + BUILTIN_TAIL
SKIPS_ALLOWLIST = "gate_skips_allowlist.txt"
SKIPS_SUFFIX = ".skips.tsv"
# `-p no:terminal` / `-pno:terminal` / `-p  no:terminal`: hides every skip.
NO_TERMINAL_RE = re.compile(r"(?:^|\s)-p\s*no:terminal(?:\s|$|['\"])")
STEP_ID_RE = re.compile(r"^[a-z0-9][a-z0-9._-]*$")


class UsageError(Exception):
    """A flag, selection or config problem; exits 2."""


@dataclass
class Options:
    only: str | None = None
    fast: bool = False
    force_fail_step: str | None = None
    skip: list[str] = field(default_factory=list)


@dataclass
class Step:
    id: str
    run: str | None = None  # None for a built-in
    fast: bool = True
    raw: dict = field(default_factory=dict)
    timeout: int | None = None


def parse_args(argv: list[str]) -> Options:
    options = Options()
    index = 0
    while index < len(argv):
        token = argv[index]
        if token in ("--only", "--force-fail-step", "--skip"):
            if index + 1 >= len(argv):
                raise UsageError(f"error: {token} requires a step ID")
            if token == "--only":
                options.only = argv[index + 1]
            elif token == "--skip":
                options.skip += [v.strip() for v in argv[index + 1].split(",") if v.strip()]
            else:
                options.force_fail_step = argv[index + 1]
            index += 2
        elif token == "--fast":
            options.fast = True
            index += 1
        else:
            raise UsageError(f"error: unknown option {token}")
    if options.fast and options.only is not None:
        raise UsageError("error: --fast and --only are mutually exclusive")
    return options


def _load_config(root: Path) -> dict:
    if str(SCRIPTS) not in sys.path:
        sys.path.insert(0, str(SCRIPTS))
    from doc_tools import config as doc_config

    doc_config.clear_cache()
    return doc_config.load(root)


def battery(root: Path) -> list[Step]:
    """The full battery in order; raises UsageError for a bad step table."""
    try:
        cfg = _load_config(root)
    except Exception as exc:  # ConfigError or an unreadable file
        raise UsageError(f"error: factory.toml: {exc}") from exc
    steps = [Step(step_id) for step_id in BUILTIN_HEAD]
    seen = set(BATTERY_IDS)
    for index, raw in enumerate(cfg["gate"]["steps"]):
        where = f"gate.steps[{index}]"
        if not isinstance(raw, dict):
            raise UsageError(f"error: factory.toml {where} must be a table")
        name, run = raw.get("name"), raw.get("run")
        if not isinstance(name, str) or not STEP_ID_RE.match(name):
            raise UsageError(
                f"error: factory.toml {where}.name must be a lowercase step ID "
                f"([a-z0-9._-]), got {name!r}"
            )
        if name in seen:
            raise UsageError(
                f"error: factory.toml {where}.name {name!r} duplicates "
                f"{'a built-in step' if name in BATTERY_IDS else 'another step'}"
            )
        if not isinstance(run, str) or not run.strip():
            raise UsageError(f"error: factory.toml {where}.run must be a non-empty string")
        fast = raw.get("fast", False)
        if not isinstance(fast, bool):
            raise UsageError(f"error: factory.toml {where}.fast must be a boolean")
        paths = raw.get("cache_paths")
        if paths is not None and (
            not isinstance(paths, list) or not all(isinstance(p, str) and p for p in paths)
        ):
            raise UsageError(f"error: factory.toml {where}.cache_paths must be a list of paths")
        if NO_TERMINAL_RE.search(run):
            raise UsageError(
                f"error: factory.toml {where} ({name}): -p no:terminal disables the "
                "pytest terminal reporter required for skip detection"
            )
        timeout = raw.get("timeout_seconds")
        if timeout is not None and (
            isinstance(timeout, bool) or not isinstance(timeout, int) or timeout <= 0
        ):
            raise UsageError(
                f"error: factory.toml {where}.timeout_seconds must be a positive integer"
            )
        seen.add(name)
        steps.append(Step(name, run, fast, dict(raw), timeout))
    steps.extend(Step(step_id) for step_id in BUILTIN_TAIL)
    return steps


def step_ids(root: Path | None = None) -> list[str]:
    """Every battery step ID for `root` (doc_check validates plan citations
    against it). Never raises: an unreadable config yields the built-ins."""
    try:
        return [step.id for step in battery(gate_common.REPO_ROOT if root is None else Path(root))]
    except UsageError:
        return list(BATTERY_IDS)


def select_steps(steps: list[Step], options: Options) -> list[Step]:
    if options.fast:
        return [step for step in steps if step.fast]
    if options.only is not None:
        requested = [value.strip() for value in options.only.split(",") if value.strip()]
        if not requested:
            raise UsageError("error: no step matches --only ''")
        known = {step.id for step in steps}
        for step_id in requested:
            if step_id not in known:
                raise UsageError(f"error: no step matches --only '{step_id}'")
        # skip-report always joins a selection so a selected step's test
        # skips are never hidden behind a GREEN.
        return [step for step in steps if step.id in requested or step.id in BUILTIN_TAIL]
    return list(steps)


# ---------------------------------------------------------------------------
# Skip collection
# ---------------------------------------------------------------------------

PYTEST_SKIPPED_RE = re.compile(r"^SKIPPED \[\d+\] (?P<loc>[^:]+(?::\d+)?): ?(?P<reason>.*)$")
# The `=====` banner is optional: `pytest -q` prints the bare summary line.
PYTEST_SUMMARY_RE = re.compile(
    r"^(?:=+ )?(?:.*?\D)?(?P<n>\d+) skipped\b.*\bin [\d.]+s\b.*?(?: =+)?$"
)
# Any pytest end-of-run summary (`1 passed in 0.1s`, `no tests ran in 0.1s`).
PYTEST_ANY_SUMMARY_RE = re.compile(
    r"^(?:=+ )?.*\b(?:passed|failed|skipped|errors?|xfailed|xpassed|deselected|"
    r"warnings?|no tests ran)\b.*\bin [\d.]+s\b"
)
# A progress line (`.s   [100%]`, `tests/test_a.py .s   [ 50%]`). Under -qq
# pytest prints no summary line when anything passed: this is then the only
# trace of a skip.
PYTEST_PROGRESS_RE = re.compile(r"^(?:\S+\.py )?(?P<marks>[.sSxXfFE]+)\s*\[\s*\d+%\]$")
PYTEST_MARKERS = ("test session starts", "short test summary info")
UNITTEST_SKIPPED_RE = re.compile(r"^(?:OK|FAILED) \(.*\bskipped=(?P<n>\d+)")


@dataclass(frozen=True)
class SkipRecord:
    step: str
    test_id: str
    reason: str


def collect_skips(step_id: str, log_path: Path, tsv_path: Path) -> list[SkipRecord]:
    """The test skips one step reported (see the module docstring)."""
    records: list[SkipRecord] = []
    wrote_tsv = tsv_path.is_file()
    if wrote_tsv:
        lines = tsv_path.read_text(encoding="utf-8", errors="replace").splitlines()
        for line in lines[1:]:
            if line.strip():
                test_id, _, reason = line.partition("\t")
                records.append(SkipRecord(step_id, test_id.strip(), reason.strip()))
    try:
        log_lines = log_path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        log_lines = []
    pytest_lines = [m for m in map(PYTEST_SKIPPED_RE.match, log_lines) if m]
    for match in pytest_lines:
        location = match.group("loc").split(":", 1)[0]
        records.append(SkipRecord(step_id, location, match.group("reason").strip()))
    if not pytest_lines:
        records += _pytest_counted_skips(step_id, [line.strip() for line in log_lines])
    if not wrote_tsv:
        for line in log_lines:
            match = UNITTEST_SKIPPED_RE.match(line.strip())
            if match:
                records.append(SkipRecord(
                    step_id, "<unittest summary>",
                    f"{match.group('n')} skipped (run the suite via scripts/unittest_skips.py "
                    "to name them)",
                ))
    return records


def _pytest_counted_skips(step_id: str, lines: list[str]) -> list[SkipRecord]:
    """Skips from pytest output without `-rs` lines: the summary count, else
    the `s` marks of the progress lines; output recognised as pytest with
    neither fails closed as an unknown skip status."""
    for line in lines:
        match = PYTEST_SUMMARY_RE.match(line)
        if match:
            return [SkipRecord(
                step_id, "<pytest summary>",
                f"{match.group('n')} skipped (run pytest with -rs to name them)",
            )]
    if any(PYTEST_ANY_SUMMARY_RE.match(line) for line in lines):
        return []  # a summary without skips
    progress = [m for m in map(PYTEST_PROGRESS_RE.match, lines) if m]
    if progress:
        skipped = sum(m.group("marks").count("s") for m in progress)
        if not skipped:
            return []
        return [SkipRecord(
            step_id, "<pytest progress>",
            f"{skipped} skipped (run pytest with -rs to name them)",
        )]
    if any(marker in line for line in lines for marker in PYTEST_MARKERS):
        return [SkipRecord(
            step_id, "<pytest output>",
            "skip status unknown: pytest output with neither a summary line nor "
            "progress lines (run pytest with -rs)",
        )]
    return []


@dataclass(frozen=True)
class AllowEntry:
    line: int
    step: str
    pattern: re.Pattern[str]
    reason: str


def load_skips_allowlist(path: Path) -> tuple[list[AllowEntry], list[str]]:
    """Entries and malformed-line errors from the skip allowlist."""
    entries: list[AllowEntry] = []
    errors: list[str] = []
    if not path.is_file():
        return entries, errors
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        parts = line.split("\t", 2)
        if len(parts) != 3 or not all(part.strip() for part in parts):
            errors.append(f"{path.name}:{number}: expected step<TAB>regex<TAB>reason")
            continue
        try:
            pattern = re.compile(parts[1].strip())
        except re.error as exc:
            errors.append(f"{path.name}:{number}: bad regex: {exc}")
            continue
        entries.append(AllowEntry(number, parts[0].strip(), pattern, parts[2].strip()))
    return entries, errors


def skip_report(log_dir: Path, log_path: Path, ran: list[str]) -> tuple[str, str]:
    """Write the skip report into `log_path`; return (status, note)."""
    entries, errors = load_skips_allowlist(SCRIPTS / SKIPS_ALLOWLIST)
    accepted: list[tuple[SkipRecord, AllowEntry]] = []
    open_skips: list[SkipRecord] = []
    used: set[int] = set()
    for step_id in ran:
        for record in collect_skips(
            step_id, log_dir / f"step_{step_id}.log", log_dir / f"step_{step_id}{SKIPS_SUFFIX}"
        ):
            entry = next(
                (e for e in entries if e.step in (record.step, "*") and e.pattern.fullmatch(record.test_id)),
                None,
            )
            if entry is None:
                open_skips.append(record)
            else:
                used.add(entry.line)
                accepted.append((record, entry))
    with log_path.open("a", encoding="utf-8") as log:
        for error in errors:
            print(f"ERROR {error}", file=log)
        for record in open_skips:
            print(f"SKIP {record.step}\t{record.test_id}\t{record.reason}", file=log)
        for record, entry in accepted:
            print(
                f"ALLOWED {record.step}\t{record.test_id}\t{record.reason} "
                f"(allowlist line {entry.line}: {entry.reason})",
                file=log,
            )
        for entry in entries:
            if entry.line not in used:
                print(f"NOTE allowlist line {entry.line} matched no skip in this run", file=log)
        print(
            f"skip report: {len(open_skips)} open, {len(accepted)} allowlisted, "
            f"{len(errors)} allowlist error(s)",
            file=log,
        )
    if errors:
        return "FAIL", f"{len(errors)} malformed allowlist line(s)"
    unknown = sorted({r.step for r in open_skips if r.test_id == "<pytest output>"})
    counted = [r for r in open_skips if r.test_id != "<pytest output>"]
    if open_skips:
        notes = []
        if counted:
            notes.append(f"{len(counted)} test skip(s) in {', '.join(sorted({r.step for r in counted}))}")
        if unknown:
            notes.append(f"skip status unknown in {', '.join(unknown)}")
        return "SKIP", "; ".join(notes)
    return "PASS", f"{len(accepted)} allowlisted skip(s)" if accepted else ""


# ---------------------------------------------------------------------------
# Running
# ---------------------------------------------------------------------------


def _python_step(args: list[str], log_path: Path, root: Path, env: dict[str, str]) -> int:
    return gate_common.run_to_log([sys.executable, *args], log_path, cwd=root, env=env)


def run_step(
    step: Step,
    log_dir: Path,
    root: Path,
    checkout: gate_common.CheckoutState,
    ran: list[str],
) -> tuple[str, str]:
    """Run one step; return (status, note)."""
    log_path = log_dir / f"step_{step.id}.log"
    log_path.touch()
    env = dict(os.environ)
    env["GATE_LOG_DIR"] = str(log_dir)
    env["GATE_SKIPS_OUT"] = str(log_dir / f"step_{step.id}{SKIPS_SUFFIX}")
    scripts = str(SCRIPTS)
    if step.id == "skip-report":
        return skip_report(log_dir, log_path, ran)
    if step.id == "commit-bodies":
        if not checkout.known:
            _append(log_path, "commit-bodies: no git checkout here; the commit range cannot be checked")
            return "SKIP", "not a git checkout"
        args = [os.path.join(scripts, "check_commit_bodies.py"), "--since-from-config"]
        base = os.environ.get("GATE_COMMIT_BASE", "").strip()
        if base:
            args += ["--base", base]
        code = _python_step(args, log_path, root, env)
    elif step.id == "secrets":
        code = _python_step([os.path.join(scripts, "doc_check.py"), "--root", str(root), "--only", "secrets"], log_path, root, env)
    elif step.id == "doc-check":
        code = _python_step([os.path.join(scripts, "doc_check.py"), "--root", str(root)], log_path, root, env)
    else:
        key, hit = gate_cache.probe(step.raw, root)
        if hit:
            _append(log_path, f"cached PASS @ {key}")
            return "PASS", "cached"
        try:
            code = gate_common.run_to_log(step.run, log_path, cwd=root, env=env, timeout=step.timeout)
        except gate_common.StepTimeout:
            _append(log_path, f"gate: step killed after its {step.timeout}s timeout")
            return "FAIL", f"timed out after {step.timeout}s"
        if code == 0 and key is not None and collect_skips(
            step.id, log_path, log_dir / f"step_{step.id}{SKIPS_SUFFIX}"
        ):
            # A cached hit writes no test output, so skip-report would see
            # nothing: a run that logged any skip is never cached.
            _append(log_path, f"cache not recorded: {step.id} (the run logged test skips)")
        elif code == 0 and key is not None and not gate_cache.record_key(step.raw, key, root):
            _append(log_path, f"cache not recorded: {step.id} (inputs changed during the run or store failed)")
    if code != 0:
        return "FAIL", f"exit code {code}"
    return "PASS", ""


def _append(path: Path, message: str) -> None:
    with path.open("a", encoding="utf-8") as handle:
        print(message, file=handle)


def _say(line: str = "") -> None:
    """Print one console line even when the console encoding lacks its chars."""
    encoding = getattr(sys.stdout, "encoding", None) or "utf-8"
    try:
        line.encode(encoding)
    except (LookupError, UnicodeEncodeError):
        line = line.encode(encoding, "backslashreplace").decode(encoding)
    print(line, flush=True)


def _checkout_reasons(
    checkout: gate_common.CheckoutState, after: gate_common.CheckoutState | None
) -> list[str]:
    reasons = []
    if not checkout.known:
        reasons.append("checkout unknown")
    else:
        if checkout.linked:
            reasons.append("linked worktree")
        if checkout.dirty_paths:
            reasons.append(f"{checkout.dirty_paths} uncommitted path(s)")
        if after is not None and (after.sha, after.dirty_paths) != (checkout.sha, checkout.dirty_paths):
            reasons.append("tree changed during run")
    return reasons


def evidence(
    verdict: str,
    options: Options,
    checkout: gate_common.CheckoutState,
    after: gate_common.CheckoutState | None = None,
) -> tuple[bool, list[str]]:
    """Whether this run is day-close evidence, and why not. `after` is the
    checkout re-read once every step has run."""
    reasons = []
    if verdict != "GREEN":
        reasons.append(f"verdict {verdict}")
    if options.fast:
        reasons.append("--fast preset")
    if options.only is not None:
        reasons.append("--only selection")
    if options.skip:
        reasons.append("--skip requested")
    if options.force_fail_step:
        reasons.append("--force-fail-step")
    reasons += _checkout_reasons(checkout, after)
    return not reasons, reasons


def corrective(
    verdict: str,
    options: Options,
    checkout: gate_common.CheckoutState,
    after: gate_common.CheckoutState | None = None,
) -> tuple[bool, list[str]]:
    """Whether this run is corrective evidence for a close exception: a GREEN
    `--only` rerun in a clean primary checkout, not forced, tree unchanged."""
    reasons = []
    if options.only is None:
        reasons.append("not an --only rerun")
    if verdict != "GREEN":
        reasons.append(f"verdict {verdict}")
    if options.force_fail_step:
        reasons.append("--force-fail-step")
    reasons += _checkout_reasons(checkout, after)
    return not reasons, reasons


def _usage() -> str:
    return (
        "usage: scripts/gate [--fast | --only ID[,ID...]] [--skip ID[,ID...]] [--force-fail-step ID]\n"
        "exit: 0 GREEN, 1 RED, 2 usage/config error, 3 INCOMPLETE"
    )


def main(argv: list[str] | None = None, root: Path | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    root = gate_common.REPO_ROOT if root is None else Path(root)
    if any(token in ("-h", "--help") for token in argv):
        print(__doc__)
        print(_usage())
        return 0
    try:
        options = parse_args(argv)
        steps = battery(root)
        planned = select_steps(steps, options)
        planned_ids = {s.id for s in planned}
        for skip_id in options.skip:
            if skip_id not in planned_ids:
                raise UsageError(f"error: --skip '{skip_id}' is not a planned step")
            if skip_id in BUILTIN_TAIL:
                raise UsageError(f"error: --skip cannot skip {skip_id} (it guards skips)")
        if options.force_fail_step and options.force_fail_step not in planned_ids:
            raise UsageError(f"error: --force-fail-step '{options.force_fail_step}' is not a planned step")
        if options.force_fail_step in options.skip:
            raise UsageError(f"error: --force-fail-step '{options.force_fail_step}' is also skipped")
    except UsageError as exc:
        print(str(exc), file=sys.stderr)
        print(_usage(), file=sys.stderr)
        return 2

    log_dir = gate_common.make_log_dir("gate.")
    _say(f"gate: starting ({datetime.now().strftime('%Y-%m-%dT%H:%M:%S')}); logs: {log_dir}")
    checkout = gate_common.checkout_state(root)
    revision = gate_common.checkout_line(checkout)
    _say(revision)
    summary = log_dir / "summary.txt"
    summary.write_text(f"# {revision}\n", encoding="utf-8")

    results: dict[str, tuple[str, str]] = {}
    ran: list[str] = []
    aborted_by: str | None = None
    for position, step in enumerate(planned, 1):
        _say()
        _say(f"[{position}/{len(planned)}] {step.id}")
        if step.id in options.skip:
            note = "skipped by request (denied)"
            _say(f"    -> SKIP {note}")
            results[step.id] = ("SKIP", note)
            _append(summary, f"{step.id} SKIP {note}")
            continue
        start = time.monotonic()
        try:
            status, note = run_step(step, log_dir, root, checkout, ran)
        except Exception:  # a crashing step is a RED row, never a silent abort
            _append(log_dir / f"step_{step.id}.log", traceback.format_exc())
            status, note = "FAIL", "gate error (traceback in step log)"
        elapsed = time.monotonic() - start
        if step.id != "skip-report":
            ran.append(step.id)
        if step.id == options.force_fail_step:
            _say(f"    (--force-fail-step '{step.id}' requested: flipping result to FAIL for verification)")
            status, note = "FAIL", "forced"
        for line in gate_common.tail_lines(log_dir / f"step_{step.id}.log", 5):
            _say(f"    {line}")
        _say(f"    -> {status} ({elapsed:.1f}s) {note}".rstrip())
        results[step.id] = (status, note)
        _append(summary, f"{step.id} {status} {note}".rstrip())
        if step.id in PREFLIGHT_GUARD_IDS and status == "FAIL":
            aborted_by = step.id
            break

    if aborted_by:
        note = f"not run: battery aborted after preflight guard {aborted_by}"
        for step in planned:
            if step.id not in results:
                results[step.id] = ("NOTRUN", note)
                _append(summary, f"{step.id} NOTRUN {note}")

    fails = sum(1 for status, _ in results.values() if status == "FAIL")
    skipped = [step.id for step in planned if results[step.id][0] == "SKIP"]
    if aborted_by or fails:
        verdict = "RED"
    elif skipped:
        verdict = "INCOMPLETE"
    else:
        verdict = "GREEN"

    _say()
    _say("================ gate summary ================")
    _say(revision)
    for step in planned:
        status, note = results[step.id]
        _say(f"  {status:<6} {step.id:<16} {note}".rstrip())
    if checkout.linked:
        _say("gate: NOTE linked worktree checkout - this run is not day-close evidence")

    total = len(steps)
    if aborted_by:
        line = (
            f"gate: RED - ABORT: preflight guard {aborted_by} failed; fix it and re-run "
            f"(nothing after it ran); logs: {log_dir}"
        )
    elif verdict == "RED":
        line = f"gate: RED ({fails} step(s) failed); logs: {log_dir}"
    elif verdict == "INCOMPLETE":
        line = (
            f"gate: INCOMPLETE (no step failed; {len(skipped)} step(s) skipped: "
            f"{', '.join(skipped)}; a skip is not a pass); logs: {log_dir}"
        )
    elif options.fast:
        line = f"gate: GREEN (fast preset {len(planned)}/{total}; not the day-close battery); logs: {log_dir}"
    elif options.only is not None:
        line = f"gate: GREEN (selected {len(planned)}/{total} step(s) passed; not the day-close battery); logs: {log_dir}"
    else:
        line = f"gate: GREEN (full battery: all {total} steps passed); logs: {log_dir}"
    _say(line)

    after = gate_common.checkout_state(root)
    is_evidence, reasons = evidence(verdict, options, checkout, after)
    is_corrective, corrective_reasons = corrective(verdict, options, checkout, after)
    _append(summary, f"# verdict: {verdict}")
    _append(summary, "# evidence: yes" if is_evidence else f"# evidence: no ({'; '.join(reasons)})")
    _append(
        summary,
        "# corrective: yes" if is_corrective
        else f"# corrective: no ({'; '.join(corrective_reasons)})",
    )
    _say(f"gate: evidence summary {summary}")
    return {"GREEN": 0, "RED": 1, "INCOMPLETE": 3}[verdict]


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except KeyboardInterrupt:
        print("\ngate: interrupted - no verdict; this run is not evidence", file=sys.stderr)
        raise SystemExit(130)
