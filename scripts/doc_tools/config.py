"""Stdlib reader of `factory.toml` for the shipped scripts.

Mirrors the defaults of the factory CLI's config schema so a shipped script
and the CLI read one file the same way. Scripts locate the repository root by
walking up to `factory.toml`; every corpus path a doc check uses is derived
here through `layout(root)`, never hard-coded in a check.
"""

from __future__ import annotations

import copy
import hashlib
import json
import tomllib
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any

CONFIG_NAME = "factory.toml"
SCRIPTS_DIR = "scripts"
DOC_TOOLS_DIR = "scripts/doc_tools"


class ConfigError(ValueError):
    """`factory.toml` is missing, unparsable or has a wrongly typed value."""


DEFAULTS: dict[str, Any] = {
    "project": {"description": ""},
    "team": {"sprint_days": 5, "default_hours_per_day": 6, "contributors": []},
    "harness": {
        "opencode": True,
        "copilot": True,
        "superpowers_paths": [
            "~/.config/opencode/node_modules/superpowers",
            "~/.config/opencode/superpowers",
            "~/.agents/superpowers",
            "~/.agents/skills",
            "~/.claude/plugins/*/superpowers*",
            "~/.claude/skills",
            "~/.copilot/skills",
            ".github/skills",
            ".agents/skills",
        ],
    },
    "models": {"variants": {"standard": "#high", "strong": "#max"}},
    "units": [],
    "gate": {"steps": []},
    "security": {
        "sensitive_data_classes": [],
        "forbidden_paths": [".env", "*.pem"],
        "approval_required": ["cloud writes", "publication", "destructive data ops"],
    },
    "modules": {"enabled": []},
    "layout": {
        "docs": "docs",
        "process": "docs/process",
        "backlog": "docs/process/backlog.md",
        "in_flight": "docs/superpowers",
        "archive": "archive",
        "intake": "docs/intake",
        "skills": ".agents/skills",
        "root_policy_docs": ["README.md", "AGENTS.md"],
    },
    "bootstrap": {"context": []},
    # Pinned Superpowers release (git tag of obra/superpowers); vendor = synced into layout.skills.
    "superpowers": {"version": "v7.1.0", "mode": "vendor"},
    "budgets": {},
    "lanes": {"links": []},
    "commits": {"since": ""},
    # Optional doc-check registries read by scripts/doc_tools; none by default.
    "doc_check": {"policy_values": [], "status_topics": [], "journeys_dir": ""},
}


def _merge(base: dict[str, Any], over: dict[str, Any]) -> dict[str, Any]:
    out = copy.deepcopy(base)
    for key, value in over.items():
        if isinstance(value, dict) and isinstance(out.get(key), dict):
            out[key] = _merge(out[key], value)
        else:
            out[key] = copy.deepcopy(value)
    return out


def find_root(start: Path | None = None) -> Path:
    """Nearest directory at or above `start` holding `factory.toml`."""
    here = Path(start if start is not None else Path(__file__).resolve().parent).resolve()
    for candidate in (here, *here.parents):
        if (candidate / CONFIG_NAME).is_file():
            return candidate
    raise ConfigError(f"no {CONFIG_NAME} found at or above {here}")


def default_root() -> Path:
    """Repo root for a shipped script: walk up to factory.toml, else scripts/.."""
    try:
        return find_root()
    except ConfigError:
        return Path(__file__).resolve().parents[2]


def _check_types(cfg: dict[str, Any]) -> None:
    project = cfg.get("project")
    if not isinstance(project, dict):
        raise ConfigError("[project] table is required")
    for key in ("slug", "name"):
        value = project.get(key)
        if not isinstance(value, str) or not value.strip():
            raise ConfigError(f"project.{key} is required and must be a non-empty string")

    def str_list(value: Any, where: str) -> None:
        if not isinstance(value, list) or not all(isinstance(v, str) for v in value):
            raise ConfigError(f"{where} must be a list of strings")

    for key, value in cfg["layout"].items():
        if key == "root_policy_docs":
            str_list(value, "layout.root_policy_docs")
        elif not isinstance(value, str) or not value.strip():
            raise ConfigError(f"layout.{key} must be a non-empty string")
    if not isinstance(cfg["team"]["contributors"], list):
        raise ConfigError("team.contributors must be an array of tables")
    for i, person in enumerate(cfg["team"]["contributors"]):
        if not isinstance(person, dict):
            raise ConfigError(f"team.contributors[{i}] must be a table")
    for key in ("forbidden_paths", "sensitive_data_classes", "approval_required"):
        str_list(cfg["security"][key], f"security.{key}")
    str_list(cfg["modules"]["enabled"], "modules.enabled")
    str_list(cfg["lanes"]["links"], "lanes.links")
    str_list(cfg["bootstrap"]["context"], "bootstrap.context")
    for pattern, size in cfg["budgets"].items():
        if isinstance(size, bool) or not isinstance(size, int) or size <= 0:
            raise ConfigError(f"budgets[{pattern!r}] must be a positive integer (bytes)")
    if not isinstance(cfg["commits"]["since"], str):
        raise ConfigError("commits.since must be a string (a full timestamp or empty)")
    if not isinstance(cfg["units"], list):
        raise ConfigError("units must be an array of tables")


@lru_cache(maxsize=None)
def _load_cached(root_key: str) -> dict[str, Any]:
    path = Path(root_key) / CONFIG_NAME
    if not path.is_file():
        cfg = copy.deepcopy(DEFAULTS)
        cfg["_present"] = False
        return cfg
    try:
        raw = tomllib.loads(path.read_text(encoding="utf-8"))
    except (tomllib.TOMLDecodeError, UnicodeDecodeError) as exc:
        raise ConfigError(f"{path} is not valid TOML: {exc}") from exc
    cfg = _merge(DEFAULTS, raw)
    _check_types(cfg)
    cfg["_present"] = True
    return cfg


def load(root: Path) -> dict[str, Any]:
    """Parsed config with defaults filled; defaults alone when the file is absent."""
    return _load_cached(str(Path(root).resolve()))


def clear_cache() -> None:
    _load_cached.cache_clear()


@dataclass(frozen=True)
class Layout:
    docs: str
    process: str
    backlog: str
    in_flight: str
    archive: str
    intake: str
    skills: str
    root_policy_docs: tuple[str, ...]
    slug: str
    enabled_modules: tuple[str, ...]
    unit_paths: tuple[str, ...]

    @property
    def skill_prefix(self) -> str:
        return f"{self.slug}-" if self.slug else ""

    @property
    def sprint_workflow(self) -> str:
        return f"{self.process}/sprint_workflow.md"

    @property
    def sprint_workflow_templates(self) -> str:
        return f"{self.process}/sprint_workflow_templates.md"

    @property
    def sprint_workflow_reference(self) -> str:
        return f"{self.process}/sprint_workflow_reference.md"

    @property
    def security_doc(self) -> str:
        return f"{self.process}/security_and_compliance.md"

    @property
    def vision(self) -> str:
        return f"{self.docs}/vision/vision.md"

    @property
    def path_map(self) -> str:
        return f"{self.archive}/path_map.tsv"

    @property
    def archive_index(self) -> str:
        return f"{self.archive}/README.md"

    def module_enabled(self, name: str) -> bool:
        return name in self.enabled_modules


# Optional-module owner docs: checked only when the module is enabled or the
# file is present.
MODULE_DOCS: dict[str, tuple[str, ...]] = {
    "data-safety": ("DATA_SAFETY.md", "{docs}/data/data_sources.md"),
    "cloud-deploy": ("{docs}/operations/deployment.md",),
    "frontend-design-system": ("{docs}/architecture/design-system.md",),
}
DATA_SAFETY_REL = "DATA_SAFETY.md"


def layout(root: Path) -> Layout:
    cfg = load(root)
    lay = cfg["layout"]
    units = tuple(
        str(u.get("path", "")).strip("/") for u in cfg["units"]
        if isinstance(u, dict) and str(u.get("path", "")).strip("/")
    )
    return Layout(
        docs=lay["docs"].strip("/"),
        process=lay["process"].strip("/"),
        backlog=lay["backlog"].strip("/"),
        in_flight=lay["in_flight"].strip("/"),
        archive=lay["archive"].strip("/"),
        intake=lay["intake"].strip("/"),
        skills=lay["skills"].strip("/"),
        root_policy_docs=tuple(lay["root_policy_docs"]),
        slug=cfg["project"].get("slug", ""),
        enabled_modules=tuple(cfg["modules"]["enabled"]),
        unit_paths=units,
    )


def module_docs(root: Path, name: str) -> tuple[str, ...]:
    lay = layout(root)
    return tuple(p.format(docs=lay.docs) for p in MODULE_DOCS.get(name, ()))


def root_docs(root: Path) -> tuple[str, ...]:
    """Root policy docs plus DATA_SAFETY.md when present."""
    docs = list(layout(root).root_policy_docs)
    if (root / DATA_SAFETY_REL).is_file() and DATA_SAFETY_REL not in docs:
        docs.append(DATA_SAFETY_REL)
    return tuple(docs)


def contributors(root: Path) -> list[dict[str, Any]]:
    return [c for c in load(root)["team"]["contributors"] if isinstance(c, dict)]


SUPERPOWERS_LOCK_REL = ".factory/superpowers.json"


# Installed by `factory setup-skill install` (factory tool, not project content), which
# records the exact files it wrote, with their sha256, here.
SETUP_SKILL = "agentic-factory-setup"
SETUP_SKILL_RECORD_REL = ".factory/setup-skill.json"


def setup_skill_files(root: Path) -> tuple[str, ...]:
    """The setup skill's files exactly as `factory setup-skill install` wrote them.

    Only paths inside a `<skills>/agentic-factory-setup/` folder whose current
    sha256 matches the record; an edited or extra file there is checked like any
    other. A malformed record is a ConfigError (like the Superpowers lock).
    """
    path = Path(root) / SETUP_SKILL_RECORD_REL
    if not path.is_file():
        return ()
    try:
        files = json.loads(path.read_text(encoding="utf-8")).get("files")
    except (json.JSONDecodeError, UnicodeDecodeError, AttributeError) as exc:
        raise ConfigError(f"{SETUP_SKILL_RECORD_REL} is not a valid record: {exc}") from exc
    if not isinstance(files, dict) or not all(
            isinstance(k, str) and isinstance(v, str) for k, v in files.items()):
        raise ConfigError(f"{SETUP_SKILL_RECORD_REL}: files must map paths to sha256 strings")
    folders = {f"{layout(root).skills}/{SETUP_SKILL}/", f".agents/skills/{SETUP_SKILL}/"}
    exact = []
    for rel, sha in sorted(files.items()):
        if not any(rel.startswith(folder) for folder in folders) or ".." in rel.split("/"):
            continue
        target = Path(root) / rel
        if target.is_file() and not target.is_symlink() and \
                hashlib.sha256(target.read_bytes()).hexdigest() == sha:
            exact.append(rel)
    return tuple(exact)


def vendored_skill_dirs(root: Path) -> tuple[str, ...]:
    """Paths holding upstream content, exempt from doc checks: the skill dirs vendored
    by `factory superpowers sync` and the factory setup skill's recorded, unmodified
    files (`setup_skill_files`).

    Read from `.factory/superpowers.json`; only the setup skill files when absent. A
    malformed lock is a ConfigError: silently checking (or skipping) the wrong dirs
    would hide it.
    """
    base = layout(root).skills
    setup = setup_skill_files(root)
    path = Path(root) / SUPERPOWERS_LOCK_REL
    if not path.is_file():
        return setup
    try:
        lock = json.loads(path.read_text(encoding="utf-8"))
        # an interrupted sync's pending skills are vendored content too
        skills = lock.get("skills")
        pending = (lock.get("pending") or {}).get("skills", [])
        if isinstance(skills, list) and isinstance(pending, list):
            skills = sorted(set(skills) | set(pending))
    except (json.JSONDecodeError, UnicodeDecodeError, AttributeError, TypeError) as exc:
        raise ConfigError(f"{SUPERPOWERS_LOCK_REL} is not a valid lock: {exc}") from exc
    if not isinstance(skills, list) or not all(
            isinstance(s, str) and s and "/" not in s and "\\" not in s and s not in (".", "..") for s in skills):
        raise ConfigError(f"{SUPERPOWERS_LOCK_REL}: skills must be a list of directory names")
    return setup + tuple(f"{base}/{name}" for name in skills)


def is_vendored(rel: str, dirs: tuple[str, ...]) -> bool:
    return any(rel == d or rel.startswith(d + "/") for d in dirs)
