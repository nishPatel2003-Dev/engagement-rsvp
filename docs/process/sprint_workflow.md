# Shared Sprint Workflow

> **Owns:** Project-specific use of Superpowers and the sprint/day rules.
> **Read when:** starting or closing a sprint/day, planning, executing daily work or replanning.
> **Moved references:** approval/session/log and writing rules: [templates](sprint_workflow_templates.md#reference-approval-session-and-log); handoff, day close, sprint closure: [reference](sprint_workflow_reference.md).

## Bounded Context

The sprint day is the only planning unit. Do not create a separate phase layer,
phase plan, daily report, scope copy or context-summary tracker. Historical phase
files are evidence or technical sources, not a parallel schedule; read them only
for an actual task dependency or history question.

Route via AGENTS.md, then read only the workflow section the operation requires. Skeletons are for writing an artifact, not every
implementation task ([templates](sprint_workflow_templates.md)); load the applicable
Superpowers skill and its dependencies, not the whole library.

Loading is three-tier. Tier 0, every session, is set in AGENTS.md.
Tier 1, only the operation's Bounded Context row below, with loaded-set targets:
planning ≤30 KB, grooming ≤40 KB, resume ≤15 KB (initial guesses; revisit at sprint
close) — guidance for lean loads, not gates: no check enforces them. Initial context
links anchors; whole files go to the expand column (`doc_check.py` warns). Tier 2:
everything else by anchor, B-ID or range, never whole. "Vision horizons and principles"
below = [Delivery horizons](../vision/vision.md#delivery-horizons) and
[Product principles](../vision/vision.md#product-principles).

| Operation | Initial context | Expand only for |
| --- | --- | --- |
| Backlog review / grooming | Vision horizons and principles, compact backlog scan | Active brief when planning/pulling; candidate details, dependencies and owning specs |
| Sprint planning | Vision horizons and principles, active brief (its Sprint Goal and Sprint Team first), compact backlog scan | Candidate items, their owning requirements/dependencies |
| Morning planning | Brief Sprint Goal, Sprint Team, Day Goal Map/current blockers, Product principles, today's existing artifacts if any, compact backlog scan | Candidate details, relevant dependencies and the previous outcome entry |
| Implementation/resume | Approved daily design's relevant sections, assigned plan tasks and Global Constraints, existing execution ledger | Concrete owner/code/test dependencies, interface contracts, approval evidence; [execution routing](sprint_workflow_reference.md#reference-agentic-execution-detail) |
| Next day | Brief/current blockers, Sprint Team row for the day and previous day's concise outcome | Unfinished tasks or specific evidence; not all previous plans |
| Next sprint | Vision horizons and principles, backlog scan and new brief | Particular unresolved dependencies; not the closed sprint corpus |
| History question | Named owner and relevant log entry/section | Evidence needed to answer that question |
| Code change in a unit | [Architecture](../architecture/architecture.md#layout) layout plus the touched unit's section | The plan task's Files/Interfaces and the source/tests they name |

Do not reload the whole vision each morning; the table bounds it. The compact scan
covers IDs, statuses, summaries and dependency/priority fields; retrieve full rows
and owners by B-ID. Generate it per review; keep no other index or backlog snapshot.

Size budgets: numbers live in `scripts/doc_tools/budgets.py`. New backlog
entries stay actionable and concise with owner links; cleaning up existing items
needs its own evidence and scope, not silent rewriting.

### Writing and size

- Write fact-bearing lines only: no intros, recaps or restated owners; use
  tables or bullets for lists.
- Never drop requirements, commands, paths or decisions to save bytes.
- Run `scripts/doc_check.py` once before handoff.
- Over a soft budget: one pass (duplication, copies of linked owners, filler),
  then report the final size in the handoff and day log and stop.
- Over a hard budget after that pass: stop and offer to move content to its
  owner or to raise the budget in `budgets.py` (or `[budgets]` in `factory.toml`).

The brief owns current blockers and links, not completed-task history. Close each
day with a few log lines linking verification and unresolved decisions; do not
copy outputs, conversations or completed task lists. Reuse the Superpowers ledger
for resume; no second handoff/context tracker. Frozen sprint logs and old
workflow rollout docs are history, not routine inputs.

Prefer a fresh session per day or contributor handoff, rebuilt from these bounded
sources and the execution ledger; these rules limit new reading, not what a
running session already holds.

Code comments and docstrings: [templates reference](sprint_workflow_templates.md#reference-writing-and-code-comments).

## Contract and Entry Points

GitHub Copilot and OpenCode use the same AGENTS.md, this workflow,
backlog and sprint files. Invoke installed Superpowers skills by semantic name
using the harness's supported mechanism. Do not copy skill procedures into project
skills or rely on a harness-specific slash command. No new coordination skill is needed.

The sprint is 5 working days for the Sprint Team's human contributors, not
subagents. The user approves sprint design, daily design and daily
implementation plan. An existing applicable approved design can be reused; do not
repeat discovery. Approval applies only to the identified content revision. A
generated `Approved` field, task-scope confirmation or another revision's approval is
not authorization.

Skill discovery, compatibility and harness parity: [templates reference](sprint_workflow_templates.md#reference-skill-compatibility).

| Entry | Existing Superpowers flow | Project boundary |
| --- | --- | --- |
| Start/replan sprint | `brainstorming` | Agree Sprint Team, scope and 5 daily goals; stop for sprint-design approval |
| Plan today | `brainstorming` then `writing-plans` | Review backlog, agree daily design, obtain daily-plan approval |
| Implement approved work | Chosen execution skill with its TDD/review/verification dependencies | Assigned work only; honor producer and integration gates |
| Close day/replan | Existing verification evidence; `brainstorming` for changed design | The [day-close skill](../../.agents/skills/engagement-rsvp-day-close/SKILL.md); present impacts and choices; no automatic rollover |
| Close sprint | Existing verification/finishing flow | The [sprint-close skill](../../.agents/skills/engagement-rsvp-sprint-close/SKILL.md) (owner of the steps: [sprint closure](sprint_workflow_reference.md#reference-sprint-closure)); a human merges the sprint into main; no automatic publication |

This project places sprint designs in the sprint brief, daily designs in
`docs/sprintNN/days/dayDD_design.md` and plans in `docs/sprintNN/days/dayDD_plan.md`.
These are project-specific overrides of Superpowers' default document locations.
Keep its design/builder checks, plan structure, self-review and execution handoff.
Sprint start is planning-only: after approval, implementation planning happens at
each daily boundary, not 5 detailed plans upfront.

## Standing Rules

These apply to every planning session, daily design and daily plan without
re-confirmation; only an explicit user instruction overrides one. Each daily
plan lists them in its Global Constraints.

1. **Capacity.** The active brief's `## Sprint Team` block (pool contributors,
   hours per day, 0 = off). Never re-ask it each morning; ask only when it is absent
   or the team changes. Meetings, review and integration reserve fit inside those
   hours. A mid-sprint team change is material: options, the user chooses.
2. **Data and cloud safety.** Read-only work (metadata/schema inspection, dry runs,
   reads that validate a query, explore sources or sample real data) is always
   allowed. Writes, object-creating/altering DDL, destination changes, publication
   and every `[security].approval_required` item need explicit user approval
   first; plan approval is not that approval. Before the first cloud or data call of a
   session check auth with the provider's own status command; if missing or expired,
   ask the user to log in manually and wait — never reuse cookies, tokens or credential
   files ([security](security_and_compliance.md)).
   Reads keep the [DATA_SAFETY.md](../../DATA_SAFETY.md) query-policy gates.
3. **Review findings — fix all, never defer.** Every plan-implementation
   review finding (Critical, Important, Minor, re-review side observations,
   final-review findings) is fixed in the same change set; behaviour fixes go
   RED→GREEN. This overrides the Superpowers execution skills' Minor routing:
   no `minor (deferred)`, `parked` or "Deferred minors" entries, and a ruling
   cannot close a valid finding. Only two exits: a ledgered `Ruling:` with
   evidence the finding is wrong; or a fix the executor may not make (needs
   user approval, a cloud write, another contributor's file or a design change),
   which becomes a `P1` [backlog](../../docs/process/backlog.md) B-ID (finding, location, blocker)
   before the task closes, cited in the ledger and daily close. Effort, time,
   polish and "out of scope" are not blockers. **Verification ladder:** a
   behaviour fix gets one scoped re-review; a small fix (≤10 lines of doc,
   wording, NIT or test assertion; no runtime change) passes on the
   controller's diff read plus test evidence under a `Ruling:`, and the
   controller may make it. A new behaviour finding from a re-review is fixed
   RED→GREEN and passes on focused tests plus that diff read; another review
   round needs a ruling naming its risk (concurrency, data, security).
4. **Explicit deferral.** A stub, seam, placeholder or "later" is kept as a
   brief line (goal-map day, stretch, blocker) or a B-ID, never only in prose, a
   README or a log line, and its wording cites it. "Seam" is not "done".
5. **Tick at commit.** A task's plan checkboxes are ticked when it is done and
   staged in that task's own commit; the ledger's task-done line notes the
   tick. A task commit without its ticks is incomplete: fix it before the next
   task starts. The daily close only verifies, never ticks in bulk.

## Sprint Start

Only a lead or approver runs sprint start (`factory whoami --require lead,approver`);
only their approval of `sprint design rN` counts. Branch preflight, the sprint branch
and the hand-off: [branching](branching.md#lifecycle).

1. Identify the active sprint using AGENTS, then read its brief Sprint Goal
   first, place the sprint on the vision's Delivery horizons, check scope against
   its Product principles ([Bounded Context](#bounded-context)), and take a compact [backlog](../../docs/process/backlog.md) scan. Expand candidate
   details and relevant owner sections only under Bounded Context.
   Inspect existing implementation evidence when relevant; old plans are not proof.
2. Ask who from the contributor pool (`factory.toml` `[team]`) takes part and their
   hours per day; record the brief's `## Sprint Team` ([skeleton](sprint_workflow_templates.md#brief-additions)).
   A newcomer joins the pool first, with user approval.
3. Use `brainstorming` to agree revised scope, sprint outcome, acceptance conditions,
   constraints and dependencies. Capacity follows [Standing Rules](#standing-rules);
   do not assume a particular start date.
   State the sprint goal and journey in the brief's Sprint Goal block. If the
   sprint changes direction, propose the vision edit for user
   approval before the sprint design itself is approved.
4. Agree outcome goals for Days 1-5 in the brief's Day Goal Map, sized to
   Sprint Team hours. Avoid fixed backlog lists; any relevant item may be considered
   at a later morning review.
5. Use the brief as the written sprint design, keeping detailed existing owner
   specs linked rather than copied. Complete the skill's design review and user
   approval before daily planning. Log superseded direction without rewriting history.
6. Until approval the brief draft lives in the chat only (main stays clean). After
   approval, `factory branch sprint --first-day YYYY-MM-DD` (it creates `docs/sprintNN/`
   from the template when missing); write the approved brief and the sprint-start
   log entry in a commit on the sprint branch, then `factory branch push`. Nobody
   commits to main until sprint close.

For an active sprint, ask the user for today's revised scope. The previous brief
and pulls are context, not approval of the replanned sprint. Preserve completed
implementation and historical evidence; resolve pull dispositions explicitly.

## Each Morning

Morning planning steps 1-7 (design, plan, approval, pulls): [reference](sprint_workflow_reference.md#reference-morning-planning-steps).

## Execution and Integration

Use the selected execution skill, `test-driven-development`, and existing
review/verification requirements and evidence/ledger formats; do not add a second
TDD reporting system. Use the README/`factory.toml` unit commands; preserve the data and cloud gates ([Standing Rule 2](#standing-rules)). Skips
are not passes. Review findings and plan checkboxes follow
[Standing Rules](#standing-rules) 3 and 5.

Worktree isolation, remote-handoff contract and approval overrides: [reference](sprint_workflow_reference.md#reference-execution-worktrees-and-handoff).

Landing ([AGENTS](../../AGENTS.md#agentic-execution) owns it): lanes merge into your person branch, `factory branch ready` delivers it ([branching](branching.md)); never a direct push to main, sprint or day branches; tasks land their coverage rows' cases; day close per the [day-close skill](../../.agents/skills/engagement-rsvp-day-close/SKILL.md) and the [close sequence](sprint_workflow_reference.md#close-sequence).

## Daily Close and Replanning

Report accepted results, test/verification pointers, skips and unverified behavior,
unfinished work, inherited-constraint status, impact on the sprint goal and the
remaining Day Goal Map. Verify plan checkboxes, deferrals ([Standing Rule 4](#standing-rules))
and `P1` B-IDs for unfixed findings (Rule 3)
against evidence and append outcome lines to the sprint log; refresh
the brief's current blockers without copying completed tasks or test output.
Then the day-leftover sweep, as the plan's Close checklist
([skeleton](sprint_workflow_templates.md#daily-plan-additions)) words it (Standing
Rule 4; nothing rides only in scratch, workspaces or conversation).

Close answers two questions with separate evidence — day goal (walkthrough) and no regression (one full gate) — by the [close sequence](sprint_workflow_reference.md#close-sequence) and its [exceptions](sprint_workflow_reference.md#close-exceptions).

Unfinished work, final day and sprint-close re-basing: [carryover rules](sprint_workflow_reference.md#reference-carryover-and-final-day)
(at least two options, the user chooses; never auto-roll, invent a day or close a parent B-ID
by a slice).

Sprint close runs the [sprint-close skill](../../.agents/skills/engagement-rsvp-sprint-close/SKILL.md); the sprint-closure steps are in the [workflow reference](sprint_workflow_reference.md#reference-sprint-closure); the documentation close pass is the [doc-drift skill](../../.agents/skills/engagement-rsvp-doc-drift/SKILL.md)'s sprint-close mode.

## Templates and Kickoff

Skeletons (Sprint Team, Day Card, Sprint Goal, Decisions index) and kickoff prompt: [sprint_workflow_templates.md](sprint_workflow_templates.md).
