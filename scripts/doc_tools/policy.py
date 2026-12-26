"""Registered policy values and mutable status owners.

A value in the policy registry belongs to one owner document. Outside that
owner a line may restate the value only by linking the owner; a line that
states a different value is reported. The status registry works the same way
for status phrases: outside the owner a status is reported unless the line
links it.

Both registries are project data in `factory.toml`; none ship by default:

    [[doc_check.policy_values]]
    key = "default per-job cap"          # name used in findings
    owner = "DATA_SAFETY.md"             # owner doc, repo-relative
    topic = "(?i)\\bcaps?\\b"            # line must mention the topic
    value = "(?i)(?P<value>\\d+\\s*GiB)"  # value regex; `value` group if named
    expected = "50 GiB"

    [[doc_check.status_topics]]
    topic = "release status"
    owner = "docs/operations/deployment.md"
    pattern = "(?i)\\brelease\\b.{0,40}\\bblocked\\b"

The checks read current docs plus the root policy docs, skip the owner file and
closed-sprint history, and inherit the active-sprint and in-flight exemptions of
`current_docs`. Fenced code and the backlog pull-target, timing and source cells
are skipped, and a Markdown link resolving to the owner exempts the line. An
invalid registry entry is itself a finding.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from doc_tools.backlog import (
    PULLED_INTO_COLUMN,
    SOURCE_COLUMN,
    TIMING_COLUMN,
    cell_spans,
)
from doc_tools.budgets import active_sprint, is_legacy
from doc_tools.config import CONFIG_NAME, layout, load, root_docs
from doc_tools.findings import Finding
from doc_tools.layout import current_docs
from doc_tools.links import extract_links, fence_toggle, resolve_target
from doc_tools.ratchet import level

POLICY_CHECK = "policy_numbers"
STATUS_CHECK = "mutable_status"


@dataclass(frozen=True)
class PolicyValue:
    key: str
    owner_rel: str
    topic: re.Pattern[str]
    value: re.Pattern[str]
    expected: str


@dataclass(frozen=True)
class StatusTopic:
    topic: str
    owner_rel: str
    pattern: re.Pattern[str]


def _compile(entry: dict, field: str, where: str, errors: list[Finding], check: str):
    raw = entry.get(field)
    if not isinstance(raw, str) or not raw:
        errors.append(Finding(level(check), CONFIG_NAME, f"{where}.{field} is required"))
        return None
    try:
        return re.compile(raw)
    except re.error as exc:
        errors.append(Finding(level(check), CONFIG_NAME, f"{where}.{field} invalid regex ({exc})"))
        return None


def policy_values(root: Path) -> tuple[list[PolicyValue], list[Finding]]:
    entries: list[PolicyValue] = []
    errors: list[Finding] = []
    for i, entry in enumerate(load(root)["doc_check"].get("policy_values", [])):
        where = f"doc_check.policy_values[{i}]"
        if not isinstance(entry, dict):
            errors.append(Finding(level(POLICY_CHECK), CONFIG_NAME, f"{where} must be a table"))
            continue
        topic = _compile(entry, "topic", where, errors, POLICY_CHECK)
        value = _compile(entry, "value", where, errors, POLICY_CHECK)
        missing = [k for k in ("key", "owner", "expected")
                   if not isinstance(entry.get(k), str) or not entry.get(k)]
        for k in missing:
            errors.append(Finding(level(POLICY_CHECK), CONFIG_NAME, f"{where}.{k} is required"))
        if topic is None or value is None or missing:
            continue
        entries.append(PolicyValue(
            entry["key"], entry["owner"], topic, value, entry["expected"]))
    return entries, errors


def status_topics(root: Path) -> tuple[list[StatusTopic], list[Finding]]:
    entries: list[StatusTopic] = []
    errors: list[Finding] = []
    for i, entry in enumerate(load(root)["doc_check"].get("status_topics", [])):
        where = f"doc_check.status_topics[{i}]"
        if not isinstance(entry, dict):
            errors.append(Finding(level(STATUS_CHECK), CONFIG_NAME, f"{where} must be a table"))
            continue
        pattern = _compile(entry, "pattern", where, errors, STATUS_CHECK)
        missing = [k for k in ("topic", "owner")
                   if not isinstance(entry.get(k), str) or not entry.get(k)]
        for k in missing:
            errors.append(Finding(level(STATUS_CHECK), CONFIG_NAME, f"{where}.{k} is required"))
        if pattern is None or missing:
            continue
        entries.append(StatusTopic(entry["topic"], entry["owner"], pattern))
    return entries, errors


def _scoped_docs(root: Path) -> list[Path]:
    """Current docs plus the root policy docs, which every check judges."""
    found = set(current_docs(root))
    for rel in root_docs(root):
        path = root / rel
        if path.is_file():
            found.add(path)
    return sorted(found)


def _read_text(path: Path) -> str | None:
    try:
        text = path.read_text(encoding="utf-8-sig", errors="replace")
    except OSError:
        return None
    return None if "\0" in text else text


def _rel(root: Path, path: Path) -> str:
    return path.relative_to(root).as_posix()


def _links_owner(root: Path, rel: str, line: str, owner_rel: str) -> bool:
    """Whether a Markdown link in `line` resolves to the owner document."""
    for _number, target in extract_links(line):
        file_part, _, _anchor = target.partition("#")
        if not file_part:
            continue
        if resolve_target(root, rel, file_part) == owner_rel:
            return True
    return False


def _masked_line(rel: str, line: str, backlog_rel: str) -> str:
    """Backlog row with its pull-target, timing and source cells blanked."""
    if rel != backlog_rel:
        return line
    stripped = line.lstrip()
    if not stripped.startswith("| B-"):
        return line
    offset = len(line) - len(stripped)
    chars = list(line)
    spans = cell_spans(stripped)
    for column in (PULLED_INTO_COLUMN, TIMING_COLUMN, SOURCE_COLUMN):
        if column < len(spans):
            left, right = spans[column]
            for index in range(left + offset, right + offset):
                chars[index] = " "
    return "".join(chars)


def _value_text(match: re.Match[str]) -> str:
    if match.groupdict().get("value") is not None:
        return " ".join(match.group("value").split())
    return " ".join(match.group(0).split())


_NUMERIC = re.compile(r"\s*(\d+(?:\.\d+)?)\s*([A-Za-z]+)\s*")


def _canonical(value: str) -> tuple:
    match = _NUMERIC.fullmatch(value)
    if not match:
        return (" ".join(value.split()).casefold(),)
    unit = match.group(2).casefold()
    return (float(match.group(1)), unit)


def check_policy_numbers(root: Path) -> list[Finding]:
    """Lines that restate a registered value with a different value."""
    registry, findings = policy_values(root)
    if not registry:
        return findings
    backlog_rel = layout(root).backlog
    active = active_sprint(root)
    for path in _scoped_docs(root):
        rel = _rel(root, path)
        if is_legacy(rel, active, root):
            continue
        text = _read_text(path)
        if text is None:
            continue
        fence: str | None = None
        for number, line in enumerate(text.splitlines(), start=1):
            fence = fence_toggle(fence, line)
            if fence:
                continue
            masked = _masked_line(rel, line, backlog_rel)
            for entry in registry:
                if rel == entry.owner_rel:
                    continue
                if not entry.topic.search(masked):
                    continue
                if _links_owner(root, rel, line, entry.owner_rel):
                    continue
                seen: list[str] = []
                for match in entry.value.finditer(masked):
                    value = _value_text(match)
                    if _canonical(value) == _canonical(entry.expected):
                        continue
                    if value in seen:
                        continue
                    seen.append(value)
                    findings.append(Finding(
                        level(POLICY_CHECK),
                        rel,
                        f"line {number}: {entry.key} '{value}' differs from "
                        f"{entry.owner_rel} ({entry.expected})",
                    ))
    return findings


def check_mutable_status(root: Path) -> list[Finding]:
    """Status phrases for a registered topic outside their owner document."""
    registry, findings = status_topics(root)
    if not registry:
        return findings
    backlog_rel = layout(root).backlog
    active = active_sprint(root)
    for path in _scoped_docs(root):
        rel = _rel(root, path)
        if is_legacy(rel, active, root):
            continue
        text = _read_text(path)
        if text is None:
            continue
        fence: str | None = None
        for number, line in enumerate(text.splitlines(), start=1):
            fence = fence_toggle(fence, line)
            if fence:
                continue
            masked = _masked_line(rel, line, backlog_rel)
            for entry in registry:
                if rel == entry.owner_rel:
                    continue
                if not entry.pattern.search(masked):
                    continue
                if _links_owner(root, rel, line, entry.owner_rel):
                    continue
                findings.append(Finding(
                    level(STATUS_CHECK),
                    rel,
                    f"line {number}: {entry.topic} outside {entry.owner_rel}",
                ))
    return findings
