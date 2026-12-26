"""Skill identity check: frontmatter, name/folder match, prefix, trigger wording.

A skill whose frontmatter name differs from its folder is not discoverable
under the name agents are told to invoke (FAIL). Missing project prefix or a
description that summarises a workflow instead of starting "Use when" are
discovery drift (WARN). The project prefix is required only of
the layout's skills dir (prefix `<project.slug>-`); the `.opencode/skill/` seats carry no project prefix.
"""

from __future__ import annotations

import re
from pathlib import Path

from doc_tools.config import is_vendored, layout, vendored_skill_dirs
from doc_tools.findings import Finding

DOT_SKILLS_DIR = ".opencode/skill"
TRIGGER = "Use when"

_FIELD = re.compile(r"^(name|description):\s*(.*)$")


def _frontmatter(text: str) -> dict[str, str] | None:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    fields: dict[str, str] = {}
    for line in lines[1:]:
        if line.strip() == "---":
            return fields
        m = _FIELD.match(line)
        if m:
            fields[m.group(1)] = m.group(2).strip().strip("'\"")
    return None


def _check_skill(root: Path, skill: Path, prefix: str | None) -> list[Finding]:
    findings: list[Finding] = []
    rel = skill.relative_to(root).as_posix()
    folder = skill.parent.name
    fields = _frontmatter(skill.read_text(encoding="utf-8", errors="replace"))
    if fields is None or not fields.get("name") or not fields.get("description"):
        return [Finding("FAIL", rel, "missing frontmatter name/description")]
    if fields["name"] != folder:
        findings.append(Finding(
            "FAIL", rel, f"frontmatter name '{fields['name']}' differs from folder '{folder}'"))
    if prefix and not folder.startswith(prefix):
        findings.append(Finding("WARN", rel, f"skill name lacks the '{prefix}' prefix"))
    if not fields["description"].startswith(TRIGGER):
        findings.append(Finding(
            "WARN", rel, f"description should start '{TRIGGER}' (triggers, not a workflow summary)"))
    return findings


def check_skills(root: Path) -> list[Finding]:
    findings: list[Finding] = []
    lay = layout(root)
    vendored = vendored_skill_dirs(root)
    for base_rel, prefix in ((lay.skills, lay.skill_prefix), (DOT_SKILLS_DIR, None)):
        base = root / base_rel
        if not base.is_dir():
            continue
        for skill in sorted(base.glob("*/SKILL.md")):
            rel = skill.relative_to(root).as_posix()
            if is_vendored(rel, vendored) or is_vendored(skill.parent.relative_to(root).as_posix(), vendored):
                continue  # upstream skill (Superpowers, factory setup): its own naming, not the project prefix
            findings.extend(_check_skill(root, skill, prefix))
    return findings
