# Project setup report template

Write to `docs/process/project_setup_report.md`. Current state only; link
owners instead of copying their text; numbers that live in `factory.toml` are
referenced, not restated, except in the tables below that summarise it.

```markdown
# engagement-rsvp project setup

> **Owns:** how this repo was set up by the factory bootstrap — units, commands, gate steps, modules, security posture, docs map, setup approvals and open setup questions.
> **Read when:** onboarding, changing factory.toml, or checking why a setup choice was made.

## Sources

| Source (`[bootstrap] context` or chat) | Facts it supplied | Sections that cite it |
|---|---|---|

## Units

| Unit | Path | Test | Lint | Evidence |
|---|---|---|---|---|

## Gate steps

| Step | Command | Fast | Source (CI / team) |
|---|---|---|---|

Built-in steps: see `scripts/gate`.

## Modules

| Module | Enabled | Why |
|---|---|---|

## Security posture

- Sensitive data classes, forbidden paths, approval-required actions: `factory.toml` `[security]`.
- Rules: [security and compliance](security_and_compliance.md).
- Recon hazards found (paths only) and how each was resolved.

## Docs map

| Fact | Owner doc |
|---|---|
| Vision, principles, horizons, yardstick | ../vision/vision.md |
| Architecture, boundaries, decisions | ../architecture/architecture.md |
| Environments and procedures | ../operations/environments.md |
| Data sources and sensitivity | ../data/data_sources.md |
| Backlog | backlog.md |

## Setup approvals

| Section | Revision | User decision | Date |
|---|---|---|---|

## Open questions

One line per open setup question, each with its B-ID in the backlog.

## Next step

First-sprint kickoff: [OpenCode Sprint Kickoff](sprint_workflow_templates.md#opencode-sprint-kickoff).
```

Adjust the Docs map links to the real `[layout]` paths; add a row per enabled
module's owner doc. Then add the report to the AGENTS.md `index` slot.
