# Workflow Templates and Kickoff

> **Owns:** the artifact skeletons moved from the workflow core (brief additions incl. Sprint Team, daily design, daily plan additions, sprint log entries), the OpenCode sprint kickoff prompt, and the moved references: approval-identity, session-practice and log-hygiene; commits; writing and code comments; skill compatibility. Execution/handoff, day close and sprint closure: [reference](sprint_workflow_reference.md).
> **Read when:** writing one of these artifacts, kicking off a sprint, or checking approval/session/log-hygiene rules; not routine reading. [Workflow core](sprint_workflow.md) owns the sprint/day rules; this file adds placeholders, forms and the moved reference.

## Reusable Skeletons

These are placeholders, not pre-approved documents. Create daily files only when
planning that day. Keep the brief's Day Goal Map authoritative and link it from daily
designs; don't duplicate current goals or acceptance criteria across owners. The
Daily File Map is a next-day planning index; package/test inventory stays in
code/docstrings and the daily design/plan.

### Brief Additions

```markdown
## Sprint Goal
Within the section cap owned by scripts/doc_tools/consistency.py; the tier 0
steering block (above Sprint Design). User approval still gates its content.
Sprint goal: <one outcome sentence>
Journey: <vision delivery-horizon row advanced; what is deliberately left for later>
Done when: <observable conditions>
Current blockers: <unresolved facts/decisions and owner links; no history>

## Sprint Team
Capacity owner (Standing Rule 1). Contributors from the factory.toml pool; cells are
hours that day (0 = off). Changed only with user approval as a material change.

| Contributor | GitHub | Role | Day 1 | Day 2 | Day 3 | Day 4 | Day 5 |
|---|---|---|---|---|---|---|---|
| <name> | <github handle> | <developer / lead / reviewer / approver> | <hours> | <hours> | <hours> | <hours> | <hours> |

## Sprint Design
Sprint goal: <outcome sentence>
Journey: <vision delivery-horizon row advanced; what is deliberately left for later>
Done when: <observable conditions>
Scope and acceptance: <owner links and boundaries>
Capacity: <Sprint Team block above; known constraints>
Design revision: <revision>; approval evidence: <sprint-log entry or Pending>
Current blockers: <unresolved facts/decisions and owner links; no history>

## Day Goal Map
| Day | Outcome Goal | Dependencies / Constraints |
|---|---|---|
| 1 | <goal> | <constraints> |
| 2 | <goal> | <constraints> |
| 3 | <goal> | <constraints> |
| 4 | <goal> | <constraints> |
| 5 | <goal> | <constraints> |

## Daily File Map
Planning index, not a code inventory. One row per day as artifacts are created.

| Day | Design | Plan | Outcome / notes |
|---|---|---|---|
| <day> | <link when created> | <link when created> | <log date/link; manual-check result and carryover pointer> |

Next-day inputs: previous outcome (<log date>); blockers (above); next goal
(goal map); Sprint Team hours that day; candidate B-IDs (backlog; pull only on plan
approval); code/test roots and slice map (daily design/plan).
```

### Daily Design

```markdown
# Day <DD> Design
> Owns: Day <DD> selected scope and acceptance criteria.
> Read when: planning or implementing Day <DD>.
> Status: Draft; revision <revision>; approval evidence: Pending.

Goal owner: <brief goal-map link and day>
Journey: <brief Sprint Goal link; the vision horizon row today's work advances>
Available capacity: <each Sprint Team contributor's hours today per Standing Rule 1; review/integration reserve>
Selected scope: <B-IDs and bounded slices, goal contribution, non-goals>
Inherited constraints: <parent-spec runtime/framework/contract constraints touched today: landed / partial / gap, each with code evidence; every gap → task today, B-ID or brief line>
Acceptance and constraints: <observable outcomes and owner links>
Dependencies / risks: <≤5 bullets>
Options requiring user decision: <≤3 options, one line each, or None>
Design: <decisions, interfaces, files; no narrative intro>
```

### Daily Plan Additions

Use `writing-plans` for the standard header, Global Constraints, Review Focus,
task Files/Interfaces, TDD steps, verification and self-review. Global Constraints
always list the workflow's [Standing Rules](sprint_workflow.md#standing-rules);
Standing Rule 3 is its own bullet with both exits, never folded into a summary,
and the header carries the review-findings line below, under the sub-skill line.
Follow [Writing and size](sprint_workflow.md#writing-and-size); tasks carry decisions, not code bodies.
Every commit step keeps the task subject, carries the [Commits](#commits)
body (`Provenance:`, `Rulings:`, `Evidence:`) and stages the plan with that
task's checkboxes ticked ([Standing Rule 5](sprint_workflow.md#standing-rules)).
Each producer/integration task includes a remote push checkpoint before its
consumer starts, following the [remote-handoff contract](sprint_workflow_reference.md#reference-execution-worktrees-and-handoff):
lane commits are merged into the producer's person branch in the primary checkout
and only that branch is pushed ([branching](branching.md)) — checkpoint pushes after the affected
suites and doc validation pass, `factory branch ready` when the task is done; the day
close follows the [close sequence](sprint_workflow_reference.md#close-sequence).
Add these fields without replacing that structure. The skeleton's `<...>`
placeholders show the value shape and are not literal value text.

```markdown
> Owns: Day <DD> task assignment, dependencies and execution progress.
> Read when: executing or checking Day <DD> tasks.
> Status: Draft; revision <revision>; approval evidence: Pending.
> **Review findings:** fix every finding, Minor included, before its task closes; [Standing Rule 3](sprint_workflow.md#standing-rules) overrides the sub-skill's `minor (deferred)` / parking routes.

## Day Card
Tier 0 steering: read by range before anything else; within the section cap
owned by scripts/doc_tools/consistency.py. Status lives in the plan's checkboxes
below; this card never duplicates it.
Objective: <today's observable outcome, with the brief goal-map link>
Integration owner: <GitHub handle; default the sprint's lead>
Tasks (one line per task: ID, owner, link to the task heading; the owner cell decides who ticks its checkboxes per the shared-file rule in branching.md):
- <task ID> | <contributor GitHub handle> | [<task heading>](#<anchor>)
Gates that matter today (≤3 lines): <approval / cloud / no-publish gates in play; the close gate's live steps run by default — name any explicit user denial and its reason>
Blocker: <or None>

Spec: <approved daily-design link/revision and approval evidence>
Goal owner: <brief goal-map link and day>
Execution method: <user-selected approach, or Awaiting choice>

## Day-Objective Manual Check
Outcome to demonstrate: <observable day goal and its expected result>
Mode: <[walkthrough](day_goal_walkthrough.md#day-goal-walkthrough-contract) on the live system backed by named live services, or no observable runtime goal: the direct evidence>
Tip: <revision the walk runs on>
Servers: <user-run (a) or self-contained (b); ports; where the server log goes>
Driver: <the project's declared driver per the [walkthrough contract](day_goal_walkthrough.md#driver): e2e/smoke command, Playwright accessibility snapshots (browser UI only) or manual checklist; no per-day script authoring>
Starting state: <environment, served data or fixture, route, role; no private data>
Identifiers: <how each record resolves at run time from the served payload; how evidence masks it>
Interactions: <ordered user steps>
Assertions: <visible outcome per step, with the wait each may take>
Evidence: <sprint-log entry: expected vs actual per assertion, pass/fail, elapsed, unverified>

## Regression Coverage
One row per new or changed behavior; a missing case is a task today, not a close-time reminder.

| New behavior | Regression risk | Fixture | Assertion | Gate step | Task |
|---|---|---|---|---|---|
| <behavior> | <what could break> | <fixture path or served data> | <test and assertion that fails without the behavior> | <gate step ID(s) that run it> | <task that adds or updates the case> |

## Coordination
| Task | B-ID / Slice | Contributor | Prerequisites | Order / Parallelism | Effort / Uncertainty | Files | Handoff / Integration Check |
|---|---|---|---|---|---|---|---|
| <ID> | <ID/slice> | <owner> | <integrated producer or None> | <sequence> | <estimate> | <paths> | <condition, integration owner and check> |

Capacity check: <each contributor's total against today's Sprint Team hours, critical path and review reserve>
Shared-file / isolation arrangement: <exclusive ownership or isolated workspaces>
Remote handoff: <owner; person branch; commit/push authorization requested with this revision (person branches only, per the remote-handoff contract; a lane branch only for a named blocked consumer); push checkpoints; remote SHA verification; lane-branch deletion after integration; blocker if unsafe or unauthorized>
Approval request: <document/revision, scope, split and execution choice; optional hash>

## Close
- [ ] Close sequence (Day close in sprint_workflow_reference.md): start question; integrate; review fixes, affected suites, doc validation, `gate --fast` and first walk; walkthrough; one full gate; day-goal and regression evidence recorded separately; reruns per Close exceptions.
- [ ] Day close by the integration owner (the engagement-rsvp-day-close skill): ready person pull requests merged with merge commits, each unfinished branch carried or parked by the user's choice, records committed and pushed with `factory branch push`, the day branch merged into the sprint branch by pull request.
- [ ] Review-finding sweep: ledger and final message hold no `minor (deferred)`, `parked` or "Deferred minors" entry; every finding is fixed, an evidenced `Ruling:` that it is wrong, or a cited `P1` B-ID (Standing Rule 3). Any other entry fails the close.
- [ ] Verify plan checkboxes are ticked at task-done against ledger evidence and every task/close commit body is complete (the close only sweeps and verifies); report inherited-constraint status; every stub/seam/"later" left today cites a B-ID or brief line (Standing Rule 4); append outcome lines to the sprint log and record unfinished/carryover items.
- [ ] Day-leftover sweep (Daily Close in sprint_workflow.md): re-read the day's fact holders — ledger rulings, close-entry dispositions, new/changed backlog rows with their owner cells, docstring disclosures; every pending ruling, stale attribution and unverified item resolves to a B-ID, brief line, blocker or explicit unverified note (Standing Rule 4); nothing rides only in scratch, workspaces or conversation. Data-fact sweep: any data source or `docs/data/` doc touched today updates its `docs/data/data_sources.md` registry row in the same change.
```

### Sprint Log Entries

A new sprint log starts with this Decisions index block;
existing logs are untouched. The index is appended going forward and stays
within the Decisions-index cap owned by scripts/doc_tools/consistency.py.

```markdown
## Decisions index
| Date | Decision | Effect and owner link |
|---|---|---|
| <date> | <one line> | <owner doc/section or log row> |

## Entries
| <date> | Approval / revision | User approved <document/revision>; <actual decision reference>; <execution choice where relevant>; <optional hash>. |
| <date> | Day <DD> outcome | <completed task/evidence pointers>; day goal: <manual-check outcome, expected vs actual, pass/fail, unverified>; regression: <gate revision, verdict, steps failed/skipped/not run; corrective checks with revision and reason>; <unfinished work>; <remaining goal impact>; <options offered and user decision, or Pending>. |
| <date> | Sprint Team change | <old → new contributors/hours; options offered; user decision>. |
| <date> | Usage | After each sprint close, one line from the harness usage data: sessions <n>, calls <n>, top-model share <n>%, cost units <n>, average input tokens/call <n>. |
```

## Reference: approval, session and log

### Approval Identity

Give each design/plan an explicit revision when presenting it, and record the
actual user decision against that document and revision in the append-only sprint
log. Revision IDs must not be reused for material edits. Hashes or clean commit
identities may be added, but are optional: missing hashes alone do not invalidate
an otherwise evidenced revision approval. Do not impose fingerprint tooling.

Current design/plan headers link to that evidence. A pointer is not proof unless
the underlying user decision exists. If scope, criteria, assignment, dependency
contract, Sprint Team or capacity commitment changes, invalidate approval for the
changed work and present a new revision. Checkbox progress and evidence pointers may
advance without changing the approved work contract. Never invent approval dates
or accept approval from a previous revision by recency alone.

### Session practice

The top model is for brainstorming, ideation, vision, reasoning and planning; a
cheaper model applies approved edits, does mechanical doc moves and runs checks
and scripts. Cut call count: scripts over hand-run checks (backlog
[scan](../../scripts/backlog_scan.py), [doc check](../../scripts/doc_check.py)), batched
edits, no parallel subagent stress-testing of doc edits, at most one subagent
review per change set. Large inputs get a cheap ~2 KB summary first. Prefer
separate think and apply sessions; at a soft ceiling of about 60 calls, hand off
through a file rather than continuing. Grooming reads one compact scan plus full
rows by B-ID and never copies the backlog.

### Log hygiene

Mechanical checks run through [doc check](../../scripts/doc_check.py) — budgets,
links, backlog/brief consistency, Sprint Team, section caps, routing-row read sizes,
skill identity, secrets — replacing hand-computed byte counts; a log entry records
its verification line `doc check passed` plus any check that could not run. Log rows
state change, rationale and evidence, newly written rows aim ≤1.5 KB (reported, not
enforced); each log starts with a Decisions index ([Sprint Log Entries](#sprint-log-entries)).
Existing and frozen logs stay append-only and are never read whole.

### Commits

Every commit keeps its subject (task and close commits use the plan's) and
carries a body with three labelled lines; merge, revert, `fixup!` and
`squash!` commits are exempt:

- `Provenance:` B-ID/slice, approved design/plan or spec, and the source
  files/units changed.
- `Rulings:` execution decisions with their cost if wrong, or `none`.
- `Evidence:` suites and counts, `scripts/gate` / `doc_check` results, and
  skips/unverified items.

The body is the historical record; a subject-only commit is incomplete. Before
handoff or push run `python3 scripts/check_commit_bodies.py` with no `--base`:
it checks every unpushed commit (`@{upstream}..HEAD`), so never narrow the
range. The `commit-bodies` gate step and the CI workflow check the push and
pull-request range. Opt in to the same check on every push with
`git config core.hooksPath scripts/hooks`.

## Reference: writing and code comments

### Code comments and docstrings

- Code comments and docstrings state facts about the code as it is now: purpose, contracts, invariants, non-obvious constraints (the why the code doesn't show). They never record history dates, B-IDs, sprint/day/task IDs, rulings, approvals, incidents, or "previously/superseded/learned on …" narratives. Fact-type dates stay: fixture-date arithmetic, `as_of` values and clock facts. History lives in commit bodies and sprint logs; git is the record.
- New module docstrings: one-line purpose plus a pointer to the owning doc. Existing module docstrings keep their behavioural facts and gain an owner pointer. Function/method docstrings: what/returns/raises. Inline comments: only for a fact the code alone doesn't show; new code adds none unless it states such a fact.

## Reference: skill compatibility

At setup or after upgrades, check discovery and compatible contents of the selected
Superpowers route and its dependencies: `using-superpowers`, `brainstorming`,
`writing-plans`, `test-driven-development`, `verification-before-completion`,
`requesting-code-review`, `finishing-a-development-branch`, `using-git-worktrees`
and the selected `executing-plans` or `subagent-driven-development` route. For
skill changes also use `writing-skills`. `factory doctor` checks the
copy vendored in `.agents/skills` (`.factory/superpowers.json`; `factory superpowers sync`). Report missing or materially different skills and
resolve compatibility before proceeding; do not invent replacements. Matching files
do not prove runtime parity. Use the same planning-only acceptance scenario in each
harness when available and report any untested harness behavior.

## OpenCode Sprint Kickoff

Use this prompt in either harness; invoke skills with its supported mechanism:

```text
Read AGENTS.md, then the Bounded Context, Contract and Entry Points, and Sprint
Start sections of docs/process/sprint_workflow.md. Use the installed Superpowers skills,
not a replacement workflow. Check discovery/compatibility for this planning-only
operation and its dependencies. Use a compact backlog scan before expanding
candidate items. Do not load previous days, closed sprints or old workflow rollout
documents without a concrete dependency or question.

First run `factory whoami --require lead,approver` (stop unless it exits 0) and the
branch preflight in docs/process/branching.md#lifecycle: on main, clean, equal to
origin/main, `factory doctor` GREEN, no open sprint branch (else point me to the
engagement-rsvp-sprint-close skill, including its finish), no active brief on main
(an old-style sprint finishes the current way; the branch flow starts next sprint).

Start planning the next sprint. Run `factory team list`, then ask me who from the
contributor pool ([team] in factory.toml) is taking part and their hours for each of the
5 sprint days for the brief's Sprint Team block. Until I approve the sprint design,
show the brief draft (Sprint Goal, Sprint Team, Day Goal Map) in this chat only and
write no file: the working tree on main must stay clean. Ask me for the
revised sprint scope before relying on old deliverables or pulls. Preserve completed
work and historical evidence. Read the vision's Delivery horizons and Product
principles, and state the sprint goal and journey for the brief's Sprint Goal block.
Use brainstorming to agree the sprint goal, scope, acceptance conditions and the
5-day high-level Day Goal Map sized to the Sprint Team hours; apply the
workflow's Standing Rules. Keep detailed daily backlog selection and implementation
plans for each morning. Follow the existing design review and approval gates.

Present the sprint design for my approval and stop. After I approve it, run
`factory branch sprint --first-day <first sprint day as YYYY-MM-DD>` (it creates
docs/sprintNN/ from the template when missing), then on the sprint branch write the
approved brief (Active, Sprint Team, Day Goal Map) and the sprint-start log entry,
commit (schema) and `factory branch push`. Tell me: "Sprint branch <name> is ready.
Each morning, run the planning-sprint-day skill." and that nobody commits to main
until sprint close. Do not implement, execute product code, run cloud writes/DDL or
fabricate approval, team or daily goals.
```
