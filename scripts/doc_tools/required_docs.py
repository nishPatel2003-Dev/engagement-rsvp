"""Framework docs every factory repo carries, plus enabled-module owner docs.

The fixed framework set is AGENTS.md, README.md, the process docs (sprint
workflow, its templates, backlog, security and compliance) and the vision
doc, at the paths `[layout]` resolves. An enabled module's owner docs are
required too; a disabled module's docs are never required.
"""

from __future__ import annotations

from pathlib import Path

from doc_tools.config import CONFIG_NAME, layout, load, module_docs
from doc_tools.findings import Finding
from doc_tools.ratchet import level

CHECK = "required_docs"


def required_docs(root: Path) -> list[str]:
    lay = layout(root)
    required = [
        "AGENTS.md",
        "README.md",
        lay.sprint_workflow,
        lay.sprint_workflow_templates,
        lay.sprint_workflow_reference,
        lay.backlog,
        lay.security_doc,
        lay.vision,
    ]
    for module in lay.enabled_modules:
        required.extend(module_docs(root, module))
    return list(dict.fromkeys(required))


def check_required_docs(root: Path) -> list[Finding]:
    findings: list[Finding] = []
    if not load(root).get("_present"):
        findings.append(Finding(
            level(CHECK), CONFIG_NAME, f"{CONFIG_NAME} absent at the checked root"))
    for rel in required_docs(root):
        if not (root / rel).is_file():
            findings.append(Finding(level(CHECK), rel, "required framework doc is missing"))
    return findings
