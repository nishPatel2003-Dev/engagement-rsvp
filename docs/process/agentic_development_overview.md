# Agentic Development Overview

> **Owns:** the one-page map of the agentic development scaffold and how work moves through it; facts and rules live in the linked owners.
> **Read when:** onboarding contributors or stakeholders, or explaining how the team and agents plan, build, document and groom work.

## Scaffold at a glance

| Layer | Location | Role | Owner |
| --- | --- | --- | --- |
| Entry points and routing | `AGENTS.md`, `README.md`, `.github/copilot-instructions.md` | Shared Copilot/OpenCode context and task routing plus human doc map | [AGENTS.md](../../AGENTS.md), [README.md](../../README.md#documentation-entry-points) |
| Factory config | `factory.toml`, `.factory/` | Units, contributor pool, seat pins, gate steps, security lists, modules; install manifest | `factory.toml` |
| Project skills | `.agents/skills/engagement-rsvp-*/SKILL.md` | Domain procedures for bootstrap, morning planning, backlog items/grooming, doc drift and handoffs | [Reading matrix](../../AGENTS.md#reading-matrix) |
| OpenCode seats and wave runner | `.opencode/agent/*.md`, `.opencode/skill/parallel-plan-execution/SKILL.md` | Subagent charters (`researcher`, `coder-lite`, `coder`, `coder-strong`, `reviewer-lite`, `reviewer`, `reviewer-strong`, `general`) and dependency-wave runner | [Agentic execution](../../AGENTS.md#agentic-execution) |
| Superpowers | Installed externally (outside repo) | Brainstorming, plan writing, subagent/inline execution, TDD, review, verification, worktrees and branch finishing | [Skill compatibility](sprint_workflow_templates.md#reference-skill-compatibility), [Contract and Entry Points](sprint_workflow.md#contract-and-entry-points) |
| Process, templates and backlog | `docs/process/`, `docs/sprintNN/`, `docs/superpowers/` | Sprint/day workflow, skeletons/checklists, security rules, `B-ID` backlog, active sprint artifacts and in-flight specs/plans | [sprint_workflow.md](sprint_workflow.md), [sprint_workflow_templates.md](sprint_workflow_templates.md), [sprint_workflow_reference.md](sprint_workflow_reference.md), [security_and_compliance.md](security_and_compliance.md), [backlog.md](../../docs/process/backlog.md) |
| Scripts and local gate | `scripts/`, `scripts/doc_tools/` | Backlog scan, doc checks/budgets, secrets scan, commit-body check and bash gate (`scripts/gate`) | [Scripts reference](scripts_reference.md), [gate](../../README.md#one-shot-regression-gate), [glossary](glossary.md) |
| CI | `.github/workflows/engagement-rsvp-*.yml` | Offline fast gate and commit-body check on pull requests and pushes | [Commits](sprint_workflow_templates.md#commits) |

## Development process

```mermaid
flowchart LR
    B["Bootstrap"] --> S["Sprint start"]
    S --> MP["Morning plan"]
    MP --> AD["Approved day"]
    AD --> EX["Execute & review"]
    EX --> DC["Day close"]
    DC -->|next sprint day| MP
    DC -->|final day| SC["Sprint close"]
```

- **Bootstrap:** after `factory init`, the [bootstrap skill](../../.agents/skills/engagement-rsvp-bootstrap/SKILL.md) fills the project slots (vision, architecture, operations, boundaries, first backlog) with per-section approval and hands over to the first sprint's kickoff; it never plans the sprint.
- **Shared harness contract:** GitHub Copilot and OpenCode share `AGENTS.md`, workflow, backlog and `docs/sprintNN/` files; human contributors own scope and approvals ([Contract and Entry Points](sprint_workflow.md#contract-and-entry-points)).
- **Bounded reading:** Sessions load Tier 0 from [AGENTS.md](../../AGENTS.md), Tier 1 from the operation's [Bounded Context](sprint_workflow.md#bounded-context) row, and Tier 2 by anchor, `B-ID` or range rather than whole files or past sprint logs.
- **Capacity:** the brief's Sprint Team block names the contributors from the `factory.toml` pool and their hours per day; morning planning splits work by named contributor ([Standing Rule 1](sprint_workflow.md#standing-rules)).
- **Sprint and morning planning:** [Sprint Start](sprint_workflow.md#sprint-start) ([kickoff prompt](sprint_workflow_templates.md#opencode-sprint-kickoff)) records the Sprint Team, approved sprint design and daily goal map in `docs/sprintNN/sprintNN_brief.md`. [Each Morning](sprint_workflow.md#each-morning) writes `docs/sprintNN/days/dayDD_design.md` and `dayDD_plan.md` — overriding Superpowers' default locations — and waits for approval before [Execution and Integration](sprint_workflow.md#execution-and-integration).
- **Close and replanning:** [Daily Close and Replanning](sprint_workflow.md#daily-close-and-replanning) checks the day goal and regression gate, appends outcome lines to `sprintNN_log.md`, sweeps leftover rulings, and presents carryover options without auto-replanning; [sprint closure](sprint_workflow_reference.md#reference-sprint-closure) freezes the sprint and sweeps temporary workspaces.

## Project skills and agent seats

| Skill (`.agents/skills/`) | Use when |
| --- | --- |
| [engagement-rsvp-bootstrap](../../.agents/skills/engagement-rsvp-bootstrap/SKILL.md) | First setup after `factory init`: recon, interview and fill the project slots. |
| [engagement-rsvp-planning-sprint-day](../../.agents/skills/engagement-rsvp-planning-sprint-day/SKILL.md) | Facilitating morning planning, selecting the sprint day's scope, or preparing its design and implementation plan across contributors. |
| [engagement-rsvp-backlog-items](../../.agents/skills/engagement-rsvp-backlog-items/SKILL.md) | Raising or recording a new item, follow-up, idea, request or bug in `backlog.md`, checking overlaps and setting user story, priority and timing. |
| [engagement-rsvp-backlog-grooming](../../.agents/skills/engagement-rsvp-backlog-grooming/SKILL.md) | Reviewing, cleaning up, re-prioritising or auditing `backlog.md` via proposal/apply passes. |
| [engagement-rsvp-doc-drift](../../.agents/skills/engagement-rsvp-doc-drift/SKILL.md) | Auditing or repairing docs and agent guidance across audit-only, ad hoc repair and sprint-close modes. |
| [engagement-rsvp-prompt-handoff](../../.agents/skills/engagement-rsvp-prompt-handoff/SKILL.md) | Converting intent into an evidence-grounded standalone prompt for another agent without executing the task. |

Orchestrators delegate recon (`researcher`), tiered coding (`coder-lite`, `coder`, `coder-strong`), command chores (`general`) and tiered review (`reviewer-lite`, `reviewer`, `reviewer-strong`) in `.opencode/agent/` using the task-tier routing and model pins in [Agentic execution](../../AGENTS.md#agentic-execution), verifying diffs and outputs directly. Plans with independent tasks run parallel-plan-execution in dependency waves on top of Superpowers `subagent-driven-development`; single-chain plans run `subagent-driven-development` sequentially, and explicit user requests for inline execution (or harnesses without seats) run inline.

## Documentation maintenance

- **Ownership:** Each file has one document type and each fact has one owner; summaries link owners without restating mutable status, numbers or policy values ([Documentation rules](../../AGENTS.md#documentation-rules)).
- **Headers and routes:** Current `docs/` files start with `Owns:` and `Read when:` (READMEs and active day files exempt); new current docs outside `docs/sprintNN/` and `docs/superpowers/` register in [AGENTS.md Index](../../AGENTS.md#index) and are reachable from [README entry points](../../README.md#documentation-entry-points).
- **Slots:** project content in templated docs lives only between `factory:slot` markers; unfilled slot bodies are reported as INFO until the bootstrap skill fills them.
- **Checks and drift repair:** `scripts/doc_check.py` (`scripts/doc_tools/`) enforces headers, links/anchors, policy/status ownership, history/sprint-ref rules, backlog sync, Sprint Team, secrets and file budgets owned by `scripts/doc_tools/budgets.py` ([Writing and size](sprint_workflow.md#writing-and-size)). The [doc-drift skill](../../.agents/skills/engagement-rsvp-doc-drift/SKILL.md) handles semantic audits, ad hoc repairs and the sprint-close archive pass.
- **History separation:** Current docs hold live state; in-flight cross-cutting specs/plans sit in `docs/superpowers/`, `sprintNN_log.md` is append-only for sprint decisions/outcomes, and history lives in git and `archive/` ([History logs](../../AGENTS.md#history-logs)).

## Backlog maintenance

- **Scanning and structure:** [backlog.md](../../docs/process/backlog.md) owns open, deferred, unresolved and pulled work (`B-ID` is the sole pull unit under `E-xx` epics and `US-xx` user stories). Agents run `scripts/backlog_scan.py` first and expand `B-ID` rows on demand ([Bounded Context](sprint_workflow.md#bounded-context)).
- **Items vs grooming:** the backlog-items skill adds or merges individual items; the backlog-grooming skill audits and cleans the table with cited evidence.
- **Pulls, blockers and close:** Pulls (`Status = Pulled`, `Pulled into sprintNN`) land only after daily-plan approval, scheduling `B-ID` slices without a second tracker. Permission- or ownership-blocked review findings become `P1` `B-IDs` before task close ([Standing Rule 3](sprint_workflow.md#standing-rules)). [Sprint closure](sprint_workflow_reference.md#reference-sprint-closure) deletes done `B-IDs` (cited in commits and `sprintNN_log.md`) and returns unfinished pulls to `Open`.

## Workflows and gates

- **Approvals and data:** User approval gates sprint design, daily design, daily plan and material changes ([Workflow Gates](../../AGENTS.md#workflow-gates)). Read-only data access is allowed after an auth check; writes, DDL, destinations and publication require explicit approval ([Standing Rule 2](sprint_workflow.md#standing-rules), [security](security_and_compliance.md)).
- **Execution and review:** Tasks run TDD and focused suites ([Focused Validation](../../AGENTS.md#focused-validation)), tick plan checkboxes in the task commit, and fix every review finding — including minors — unless ruled wrong with evidence or logged as a blocked `P1` `B-ID` ([Standing Rules](sprint_workflow.md#standing-rules)).
- **Commits:** Non-exempt commits include a subject plus `Provenance:`, `Rulings:` and `Evidence:` lines ([Commits](sprint_workflow_templates.md#commits)), checked locally by `scripts/check_commit_bodies.py`.
- **Landing and day close:** Lanes merge into the contributor's person branch in the primary checkout, delivered by `factory branch ready` — never a direct push to main, sprint or day branches, never a worktree gate run as evidence ([branching](branching.md), [Execution, worktrees and handoff](sprint_workflow_reference.md#reference-execution-worktrees-and-handoff)). The integration owner closes the day with the day-close skill and the [close sequence](sprint_workflow_reference.md#close-sequence): whole-branch review, day-goal walkthrough and one primary-checkout run of `scripts/gate` ([gate and `--fast` preset](../../README.md#one-shot-regression-gate)).
