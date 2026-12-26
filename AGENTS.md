# engagement-rsvp Context

Copilot/OpenCode entry point: read only your task row; links aren't auto-loaded, paths
project-relative.

<!-- factory:slot project-context -->
Mobile-first bilingual (EN/GU) engagement RSVP site: guest site (phone + surname login, per-household RSVP) and admin site
(guests, WhatsApp click-to-chat invites, per-household headcount dashboard, CSV). Detail in [vision](docs/vision/vision.md).
<!-- /factory:slot -->

Tier 0, every session: this file, the active brief's Sprint Goal and today's
`## Day Card`, by range first; else the Bounded Context row, by anchor, B-ID or range.
`scripts/backlog_scan.py` scans the backlog; `scripts/doc_check.py` replaces byte
checks.

## Reading matrix

`<S>` = `docs/sprintNN/`, highest NN whose brief isn't Closed; files use prefix `sprintNN_`.

| Task | Read | Only if needed |
|---|---|---|
| Any | this file | README.md |
| First setup / fill project docs | [bootstrap skill](.agents/skills/engagement-rsvp-bootstrap/SKILL.md) | `factory.toml` |
| Query or data-source change | [data safety](DATA_SAFETY.md) | [registry](docs/data/data_sources.md) |
| Job run, deploy, environment choice | [environments.md](docs/operations/environments.md) | — |
| Credentials, sensitive data, cloud/MCP write, auth failure | [security](docs/process/security_and_compliance.md) | — |
| Record an outcome | brief status line | append `<S>/sprintNN_log.md` |
| New code/test | boundaries below, assigned daily design/plan tasks, nearby tests, README commands | [architecture](docs/architecture/architecture.md#layout) |
| Groom, plan, execute/resume, next day/sprint, code change | that operation's [Bounded Context](docs/process/sprint_workflow.md#bounded-context) row, [planning-sprint-day skill](.agents/skills/engagement-rsvp-planning-sprint-day/SKILL.md), the [walkthrough contract](docs/process/day_goal_walkthrough.md#day-goal-walkthrough-contract) | its expand column |
| Commit / close | [Commits](docs/process/sprint_workflow_templates.md#commits) | — |
| Close the day (integration owner) | [day-close skill](.agents/skills/engagement-rsvp-day-close/SKILL.md) | [branching](docs/process/branching.md) |
| Close the sprint, or finish after its merge | [sprint-close skill](.agents/skills/engagement-rsvp-sprint-close/SKILL.md) (lead/approver) | [branching](docs/process/branching.md) |
| Raise / pull / groom a backlog item | compact scan, [backlog-items skill](.agents/skills/engagement-rsvp-backlog-items/SKILL.md), [backlog-grooming skill](.agents/skills/engagement-rsvp-backlog-grooming/SKILL.md) | full rows by B-ID; its brief; [vision horizons](docs/vision/vision.md#delivery-horizons) |
| Hand off work to another agent | [prompt-handoff skill](.agents/skills/engagement-rsvp-prompt-handoff/SKILL.md) | — |
| Team change (join/leave/hours) | [team-change skill](.agents/skills/engagement-rsvp-team-change/SKILL.md) | — |
| New information (transcript, notes, decision) | [intake skill](.agents/skills/engagement-rsvp-intake/SKILL.md) (lead/approver) | — |
| History question (why a past decision) | [archive/](archive/) tree | [archive README](archive/README.md) index, then `git log --follow -- <path>` |
| UI look and feel / new page | [design system](docs/architecture/design-system.md) | plan tasks |
| Run a script, read a doc-check finding, unclear term | [scripts reference](docs/process/scripts_reference.md) | [glossary](docs/process/glossary.md) |
| Doc audit/tidy; skill or routing change | [doc-drift skill](.agents/skills/engagement-rsvp-doc-drift/SKILL.md), `doc_check.py` output | owners its findings name |
<!-- factory:slot matrix-rows -->
| Guest data, schema, `guest_*` functions | [supabase](docs/data/supabase.md) | [DATA_SAFETY.md](DATA_SAFETY.md) |
<!-- /factory:slot -->

## Index

Docs open with **Owns**/**Read when** (READMEs exempt).

- `./`: README.md, `factory.toml` (units, pool, seats, gate, security), DATA_SAFETY.md.
- `docs/architecture/`: architecture.md, design-system.md.
- `docs/operations/`: environments.md.
- `docs/data/`: data_sources.md registry + children.
- `docs/process/`: workflow core, templates, reference, walkthrough, branching, security, scripts, glossary, backlog
  ([map](docs/process/agentic_development_overview.md)).
- `docs/vision/`: vision.md (horizons/principles/yardstick).
- `docs/sprintNN/`: sprintNN_brief.md (scope/goals/team/blockers/file map),
  sprintNN_log.md; daily `days/dayDD_design.md`, `days/dayDD_plan.md`.
- `docs/superpowers/`: in-flight specs/plans only.
- `archive/`: history (closed sprints, delivered designs/plans); via the history row.
- `.agents/skills/`: project skills (`engagement-rsvp-*`).
- `.opencode/`: agent seats + parallel-plan-execution skill.
- `scripts/`: gate, doc check, backlog scan, commit-body check, branch guard, hooks.
<!-- factory:slot index -->
- `docs/data/supabase.md` (tables, data classes); `docs/process/project_setup_report.md` (setup record).
- Event content: `web/content/*.json` (planned).
<!-- /factory:slot -->

Goals aren't implementation proof. Report inaccessible sources; invent none.

## Commits

Every commit: subject + Provenance/Rulings/Evidence
([schema](docs/process/sprint_workflow_templates.md#commits)).

## Agentic execution

Session agent delegates, then reads diff and real output — a worker's word is
never verified.
Recon to `researcher`, implementation to the `coder` seat at
the matching tier, chores (builds, tests, lint, git) to `general`,
review to a `reviewer` seat; only trivial reads and commands run inline.
Dispatch seats in background; take results as they land.
Before a blocking question, dispatch every ready seat not needing its answer.
Repo gates bind; honor explicit inline-execution choice.

| Task `Tier:` | Implementer | Reviewer | Variant |
|---|---|---|---|
| `lite` | `coder-lite` | `reviewer-lite` | — |
| `standard` | `coder` | `reviewer` | `#high` |
| `strong` | `coder-strong` | `reviewer-strong` | `#max` |

Reviews mirror task tier plus diff risk: lite never gets a strong reviewer. Seats pin
`model:` from `factory.toml` `[models]` (owner); a rename repins config and seat files in
one commit; unpinned seats silently inherit the parent model, so never drop a pin to fix a
dispatch.
Plans with two or more independent tasks run the parallel-plan-execution skill; a single
chain runs Superpowers subagent-driven-development.
Fix-speed rules, unlabelled-work tiers and plan execution routing: [agentic execution
detail](docs/process/sprint_workflow_reference.md#reference-agentic-execution-detail).

Landing: merge the lane into your person branch in the primary checkout, push it,
`factory branch ready`; never push to main, sprint or day branches directly
([branching](docs/process/branching.md)); never a worktree gate run as evidence.

Review findings follow [Standing Rule 3](docs/process/sprint_workflow.md#standing-rules).

## Workflow Gates

Use installed Superpowers; never defer Minors (Standing Rule 3). User approval of
sprint and daily design/plan revisions gates execution (pulls, dependencies, approval
evidence).
Offer options on material changes/carryover; never auto-replan. Planning units are days,
not phases: targeted reads, no past-day/sprint reloads or duplicate trackers, within
context budgets.

## History logs

- Docs hold current facts and direction, git commits history. Delete stale content; the
  commit body says what and why.
- Append-only logs: sprint decisions/outcomes (change, rationale, date), not cleanup.
- Prefer git log; read logs for relevant decisions, approvals or outcomes only, never as
  authority.

## Documentation rules

- One owner per fact; elsewhere link: update the owner, then references; numbers
  live only there, and briefs and indexes hold states and pointers.
- Status = current state only.
- Fix stale owners in place; mark conflicting copies `CONFLICT Cn` and resolve with a
  dated entry in the owning sprint log.
- Budgets: numbers in `scripts/doc_tools/budgets.py` (overrides: `[budgets]` in
  `factory.toml`); rules in the [workflow](docs/process/sprint_workflow.md#writing-and-size);
  a raise needs approval.
- Project content in templated docs lives only in `factory:slot` blocks (bootstrap fills them).
- At sprint close: the [sprint-closure steps](docs/process/sprint_workflow_reference.md#reference-sprint-closure) (owner).
- Backlog: sprints pull `docs/process/backlog.md` items into the brief by
  B-ID (Status `Pulled`, Pulled into `sprintNN`); new follow-ups get new B-IDs;
  history goes to the active sprint log, else git commits.
- Index new docs outside sprintNN dirs here.

## Implementation Boundaries

- Always on: [security and compliance](docs/process/security_and_compliance.md) — no
  credentials, private data or exports in commits; no destination/publication change
  without approval; MCP writes are live.
- Data and cloud: read-only after an auth check; writes need prior approval
  ([Standing Rule 2](docs/process/sprint_workflow.md#standing-rules)); query
  policy in [DATA_SAFETY.md](DATA_SAFETY.md).
- Server ops: user-owned servers are verified, never started, restarted or stopped;
  otherwise start, verify and stop in ONE tool call with port + tree checks, never
  foreground-block or leave one running ([server modes](docs/process/day_goal_walkthrough.md#server-modes)).
<!-- factory:slot boundaries -->
- Code: [architecture boundaries](docs/architecture/architecture.md#boundaries-and-dependencies); data: [DATA_SAFETY.md](DATA_SAFETY.md).
- Never commit real guest data, unapproved photos, `.env*` files or Supabase keys; production is admin-only.
<!-- /factory:slot -->

## Focused Validation

Run the smallest relevant suite from the root: unit `test`/`lint` in `factory.toml`
`[[units]]`, listed in [README Verification](README.md#verification).

Day close runs the gate (`scripts/gate`; README) once after the walk ([close sequence](docs/process/sprint_workflow_reference.md#close-sequence)).
Unset opt-in live fixtures mean offline; skips are not passes. Report checks, skips and
unverified items; add regression coverage when behavior changes.
