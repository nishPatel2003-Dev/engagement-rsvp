"""Shared helpers for the gate runner and its PASS cache.

The platform differences live here: checkout identity (revision, dirty path
count, primary or linked worktree), temp log directories, running one step
command into its own log with process-group teardown, and log tails. Stdlib
only; the gate imports this module, it is never run directly.
"""

from __future__ import annotations

import os
import shutil
import signal
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]


def is_windows() -> bool:
    return os.name == "nt"


# On Windows `bash` on PATH may be System32's WSL launcher, which fails with no
# distro installed; Git Bash is the supported shell there.
_WSL_LAUNCHER_DIR = "\\windows\\system32\\"
_GIT_BASH_SUFFIXES = (("bin", "bash.exe"), ("usr", "bin", "bash.exe"))


def is_wsl_launcher(path: str) -> bool:
    return _WSL_LAUNCHER_DIR in path.replace("/", "\\").lower()


def _git_bash_candidates(env: dict[str, str]) -> list[str]:
    roots = [r"C:\Program Files\Git"]
    for var, sub in (("ProgramFiles", "Git"), ("ProgramW6432", "Git"), ("LOCALAPPDATA", r"Programs\Git")):
        if env.get(var):
            roots.append(env[var].rstrip("\\/") + "\\" + sub)
    found: list[str] = []
    for root in dict.fromkeys(roots):
        for parts in _GIT_BASH_SUFFIXES:
            found.append("\\".join((root, *parts)))
    return found


def find_bash(env: dict[str, str] | None = None) -> str | None:
    """The bash that runs project steps, or None when no usable bash exists.

    `FACTORY_BASH`, then `$BASH` (set when the gate is launched from bash), win
    when they name an existing file. On Windows a PATH hit inside System32 (the
    WSL launcher) is passed over for a Git Bash install; elsewhere it is
    `shutil.which("bash")`.
    """
    env = os.environ if env is None else env
    for var in ("FACTORY_BASH", "BASH"):
        value = env.get(var, "").strip()
        if value and os.path.isfile(value) and not (is_windows() and is_wsl_launcher(value)):
            return value
    found = shutil.which("bash")
    if not is_windows():
        return found
    if found and not is_wsl_launcher(found):
        return found
    for candidate in _git_bash_candidates(env):
        if os.path.isfile(candidate):
            return candidate
    return None


@dataclass(frozen=True)
class CheckoutState:
    """Git identity and cleanliness for a checkout; every field None when
    git cannot describe it (not a repository, git missing, a git error)."""

    sha: str | None
    dirty_paths: int | None
    linked: bool | None

    @property
    def known(self) -> bool:
        return self.sha is not None and self.dirty_paths is not None and self.linked is not None


UNKNOWN_CHECKOUT = CheckoutState(None, None, None)


def run_git(root: Path, *args: str) -> str | None:
    """Stdout of a read-only git command run in `root`, or None on any failure."""
    try:
        result = subprocess.run(
            ["git", "-C", str(root), *args],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
            timeout=15,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    if result.returncode != 0:
        return None
    return result.stdout


def _normalize(value: str, base: Path) -> str:
    path = Path(value.strip())
    if not path.is_absolute():
        path = base / path
    try:
        path = path.resolve()
    except OSError:
        pass
    return os.path.normcase(os.path.normpath(str(path)))


def checkout_state(root: Path = REPO_ROOT) -> CheckoutState:
    """Revision, porcelain path count and linked-worktree status.

    A linked worktree is detected by `--git-dir` differing from
    `--git-common-dir`. Relative answers (older git without
    `--path-format`) are resolved against `root`.
    """
    sha = run_git(root, "rev-parse", "HEAD")
    if not sha or not sha.strip():
        return UNKNOWN_CHECKOUT
    status = run_git(root, "status", "--porcelain")
    git_dir = run_git(root, "rev-parse", "--git-dir")
    common_dir = run_git(root, "rev-parse", "--git-common-dir")
    if status is None or not git_dir or not common_dir:
        return UNKNOWN_CHECKOUT
    linked = _normalize(git_dir, root) != _normalize(common_dir, root)
    dirty = len([line for line in status.splitlines() if line.strip()])
    return CheckoutState(sha.strip(), dirty, linked)


def checkout_line(state: CheckoutState) -> str:
    """The revision/checkout line printed at startup and under each summary."""
    if not state.known:
        return "gate: revision unknown; checkout: unknown (not a git checkout or git unavailable)"
    cleanliness = "clean" if state.dirty_paths == 0 else f"{state.dirty_paths} uncommitted path(s)"
    kind = "linked worktree - not day-close evidence" if state.linked else "primary"
    return f"gate: revision {state.sha} ({cleanliness}); checkout: {kind}"


def make_log_dir(prefix: str = "gate.") -> Path:
    return Path(tempfile.mkdtemp(prefix=prefix))


class StepTimeout(Exception):
    """A step ran past its timeout; its process tree was killed."""


def _kill_tree(proc: subprocess.Popen) -> None:
    """Kill the step and every descendant (a shell `run` spawns grandchildren)."""
    if proc.poll() is not None:
        return
    try:
        if is_windows():
            # proc.kill() would stop only bash and orphan its children.
            result = subprocess.run(
                ["taskkill", "/T", "/F", "/PID", str(proc.pid)],
                capture_output=True, check=False, timeout=30,
            )
            if result.returncode != 0 and proc.poll() is None:
                proc.kill()
        else:
            os.killpg(proc.pid, signal.SIGKILL)
    except (ProcessLookupError, PermissionError, OSError, subprocess.TimeoutExpired):
        if proc.poll() is None:
            proc.kill()
    proc.wait()


def run_to_log(
    command: str | list[str],
    log_path: Path,
    *,
    cwd: Path = REPO_ROOT,
    env: dict[str, str] | None = None,
    timeout: float | None = None,
) -> int:
    """Run one step command (a bash `run` string or an argv list) with stdout
    and stderr merged into `log_path`; return its exit code. A string runs as
    `bash -c` on every OS (never the platform shell: cmd.exe on Windows).

    The child runs in its own process group so an interrupt tears down the
    whole tree (a shell `run` string spawns grandchildren), then re-raises.
    A command that cannot start is logged and returns 127. Past `timeout`
    seconds the tree is killed and StepTimeout raised.
    """
    if isinstance(command, str):
        bash = find_bash(env)
        if bash is None:
            with log_path.open("ab") as log:
                log.write(b"gate: no usable bash found (install Git Bash on Windows, or set FACTORY_BASH)\n")
            return 127
        command = [bash, "-c", command]
    kwargs: dict = {}
    if not is_windows():
        kwargs["start_new_session"] = True
    with log_path.open("ab") as log:
        try:
            proc = subprocess.Popen(
                command,
                cwd=str(cwd),
                env=env,
                stdin=subprocess.DEVNULL,
                stdout=log,
                stderr=subprocess.STDOUT,
                **kwargs,
            )
        except OSError as exc:
            log.write(f"gate: could not start step command: {exc}\n".encode("utf-8"))
            return 127
        try:
            return proc.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            _kill_tree(proc)
            raise StepTimeout(timeout) from None
        except BaseException:
            _kill_tree(proc)
            raise


def tail_lines(path: Path, count: int) -> list[str]:
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return []
    return text.splitlines()[-count:]
