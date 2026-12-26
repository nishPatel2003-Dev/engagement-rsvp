# Workflow Reference: Execution, Day Close and Sprint Closure

> **Owns:** the morning-planning steps; execution, worktrees and remote handoff; carryover and final-day rules; agentic execution detail (fix-speed rules, unlabelled tiers, plan routing); the day-close sequence, day-closure gate policy, close exceptions and the Day-Objective Manual Check rules; the sprint-closure checklist.
> **Read when:** executing or landing approved work, closing a day or closing a sprint; not routine reading. [Workflow core](sprint_workflow.md) owns the sprint/day rules; [templates](sprint_workflow_templates.md) own the skeletons; the [README](../../README.md#one-shot-regression-gate) owns gate usage.

## Reference: execution, worktrees and handoff

Follow `using-git-worktrees` with user consent and repository constraints. Never
silently create branches, move existing changes, commit, merge or push. Parallel
human work requires safe isolation or an explicit exclusive ownership/handoff
arrangement. Flag shared-file collisions before recommending parallel tasks.
Record who integrates, the producer artifact/interface, the handoff condition and
the integration check. A consumer cannot claim integrated completion against an
unintegrated producer or merely proposed interface. Independent preparation is
not delivery of the blocked task.

Every daily plan includes a remote-handoff contract: producer/integration owner, the producer's person branch, push checkpoints before dependent work, and verification. Standing sync rule: a checkpoint push is always of the producer's person branch ([branching](branching.md)) — the producer merges the lane's reviewed commits into it (primary checkout) first and pushes that tip; never a push from within a worktree, never to main, sprint or day branches.
Present commit/push authorization explicitly with that plan's approval request;
record missing authorization or destination as a blocker. During authorized
execution, push completed commits when scoped review/tests pass, commit bodies
validate, the primary checkout's affected suites and doc battery are green at the
push moment (gate the push on those checks' exit codes, and keep the evidence in
the session ledger or the commit body), and outgoing commits contain only approved
work with no secrets/private data ([security](security_and_compliance.md)). Check
the remote state; use a normal, non-force push and verify the remote branch contains
the handoff SHA before releasing the consumer. On rejection or failed checks, retain
local commits, report the blocker and keep dependent work blocked; never force-push
or overwrite another contributor's work.

Lane and task branches are temporary. Push one only when a named consumer is
blocked on that exact branch; otherwise only person branches are pushed. Once a
person branch contains a lane branch's tip, delete the lane branch locally and, if
pushed, on the remote; the plan's close lists each lane branch with its deletion
or the reason it stays. Sprint, day and person branches are deleted only by the
sprint-close finish (`factory branch prune`).

Landing is one path and it runs in the primary checkout. Each contributor merges
their lanes into their person branch there (never in a worktree), resolves
conflicts, runs the affected suites, and delivers with `factory branch ready`
(shared-file check, push, pull request into the day branch). The integration
owner merges ready person branches into the day branch at day close (merge
commits, never squash) and runs the [close sequence](#close-sequence) with its
single gate run on the merged day branch; the day branch then merges into the
sprint branch by pull request, and the sprint branch into main once, at sprint
close, by a human. Working around an occupied checkout by pushing a lane to the
remote or by gating a worktree is not allowed — a worktree gate run is not evidence.

The project's approval contract overrides execution-skill permission to rule on
material plan changes. Flag impact, present options and wait for the user before
changing goals, selection, acceptance criteria, contributor allocation, dependency
contracts or capacity commitments. Ordinary choices within the approved contract
remain delegated. Pause affected work, not necessarily unrelated approved work.
Other permissions — cloud writes, DDL, publication and read-only data access — stay
under [Standing Rule 2](sprint_workflow.md#standing-rules); this approval adds
nothing to them.

## Reference: day close

A day closes on two questions answered by separate evidence: did the team
achieve the observable day goal ([Day-Objective Manual Check](#day-objective-manual-check)),
and did the integrated change introduce a regression ([Day-closure gate](#day-closure-gate)).
Neither substitutes for the other.

### Close sequence

| Stage | What runs | Where |
|---|---|---|
| During the day | Each task lands the fixtures and focused cases its plan's Regression Coverage rows name (a case that fails without the behavior); the smallest relevant suite after each change and in-day merge; `gate --fast` only for a wide offline check, never the full battery | Task worktree or primary checkout |
| 0. Start | One bundled question: close cloud writes, others' files, a time-box with carryover; `git fetch` | Session |
| 1. Integrate | Every ready person branch merged into the day branch ([day-close skill](../../.agents/skills/engagement-rsvp-day-close/SKILL.md)), synced with the remote | Primary checkout |
| 2. Pre-close review | Background whole-branch review, findings fixed per [Standing Rule 3](sprint_workflow.md#standing-rules), affected suites, doc validation; meanwhile `gate --fast` and a first walk | Primary checkout |
| 3. Day-goal walkthrough | The plan's Day-Objective Manual Check on the integrated candidate (≤ 10–15 min total); after fixes re-walk failed or fix-touched steps | Live system backed by the intended live services, or the plan's direct evidence |
| 4. Full regression | `scripts/gate` once, after the walkthrough passes, on the merged, synced day branch | Primary checkout only |
| 5. Records | Day-goal and regression evidence as separate fields of the [outcome entry](sprint_workflow_templates.md#sprint-log-entries) | Sprint log; job IDs and auth moments in the local data evidence log ([DATA_SAFETY.md](../../DATA_SAFETY.md)) |

Standalone doc validation: `python3 scripts/doc_check.py` (the gate's doc-check
step), `python3 scripts/check_commit_bodies.py`, and every unit test that reads a
changed doc (`git grep -l '<doc path>' -- '*tests*'`).

### Day-closure gate

`scripts/gate` — the one-shot regression gate. Step order, flags, verdicts, exit codes,
skip allowlist, cache and the evidence rule are owned by the
[README](../../README.md#one-shot-regression-gate) (and `scripts/gate.py`); this section
adds only the close policy.

- **One full run per normal day.** Day-close cloud access is authorized only as far
  as the project's standing rulings and [Standing Rule 2](sprint_workflow.md#standing-rules)
  allow, unless the user explicitly denies it; it never authorizes deployment,
  publication or other writes, and keeps the auth and environment checks. Morning and
  mid-day checks use the smallest relevant suites or `gate --fast` (doc validation
  alone after a documentation-only move).
- **Evidence.** Only a run whose `summary.txt` says `# evidence: yes`, on the merged,
  synced day branch (the sprint branch at sprint close), is a full pass; record its revision, verdict, counts and skips.
  A RED or INCOMPLETE gate blocks the close until its [exception](#close-exceptions)
  row is satisfied; otherwise raise carryover.
- **Denied writes.** Only an explicit user denial of the close's writes skips
  write-dependent steps (`scripts/gate --skip <ids>`, [README](../../README.md#one-shot-regression-gate));
  record it with its reason in the Day Card. A no-cloud-writes constraint on the day's
  work does not deny the close gate. The run is INCOMPLETE, not a full pass.
- **Skips.** A skip is never a pass (INCOMPLETE per the README); an allowlist entry
  needs a reason and is itself a reviewed change.

### Close exceptions

Keep the original gate result and add the corrective evidence beside it, with
revision and reason; never relabel a skipped or unexecuted step as passed.
Documentation-only means every path in `git diff --name-only <gate revision>..HEAD`
is a `.md` file.

| Situation | Next check | Full rerun | Day met when |
|---|---|---|---|
| Clean: walkthrough passes, gate GREEN | None | No | Both are recorded |
| Walkthrough finds a defect (before the gate) | Fix with a focused failing case (RED→GREEN), affected suites, re-walk the failed steps | No: the day's one gate has not run yet | The re-walk passes and the gate is GREEN |
| Walkthrough fails in the driver, product unchanged | Setup failure (connection, servers, auth): reconnect or repair setup, controller diff read. Driver code defect: focused failing case, the driver's suite, controller diff read (no review round). Then re-walk the failed steps | No | The re-walk passes and the gate is GREEN |
| Gate finds a product regression | Focused failing case, fix, affected suites, `gate --only <failed steps>,commit-bodies,doc-check` whose `summary.txt` says `# corrective: yes`; re-walk if the fix touches the walked outcome | Only when the fix touches another passed step's runtime inputs, so its PASS no longer covers the tip; record defect, revision and reason | The rerun steps are GREEN on the fixed revision |
| Doc check fails; every other step ran and passed | Documentation-only fix, standalone doc validation | No | Doc validation is green on the corrected tip |
| The run stopped before later steps ran and every fix is documentation-only | Standalone doc validation on the corrected tip (it stands for doc-check), then a `# corrective: yes` `gate --only` run of every other planned step with no PASS row in the run's `summary.txt` | No: passed steps stand on a code-equivalent revision; unrun steps are run, never assumed | Every planned step has a PASS across the linked runs |
| User denies the close's cloud writes | `gate --skip <write step ids>` runs every read-only step; the verdict is INCOMPLETE. Walkthrough only if its planned outcome is read-only, otherwise unverified | No | Not met: record the skipped or unreached steps and offer carryover to the next authorized gate |
| User denies all live access | Offline checks only (`gate --fast`); walkthrough and live steps cannot run | No | Not met: both questions unverified; offer carryover |

### Day-Objective Manual Check

Every approved daily plan names one reproducible check of the observable day
goal, written at morning planning ([Daily Plan Additions](sprint_workflow_templates.md#daily-plan-additions)). Its
`Driver:` is the project's declared driver ([Driver](day_goal_walkthrough.md#driver)). Its contract — applicability, preconditions,
server modes, driver, time budget, waiting, assertions, records, defects and
cleanup, and what each remaining field must contain (outcome, starting state,
identifiers and interactions are shaped inline above) — is owned by the
[day-goal walkthrough contract](day_goal_walkthrough.md). Two rules stay here: a page
load, a mocked response and the gate's fixed e2e steps never substitute for it; and
not run or failed leaves the day unverified/blocked, not met, with carryover options
presented.

## Reference: sprint closure

**Sprint-closure gate:** the [sprint-close skill](../../.agents/skills/engagement-rsvp-sprint-close/SKILL.md) runs these steps on the sprint branch, as part of the AGENTS and backlog close rules, then one gate on that tip; the final sprint-log entry records the gate evidence and the other outcomes, and only then is the log frozen; the same evidence goes in the sprint → main pull request a human merges:

1. Mark the brief `Closed`; freeze its log after the final entry records the gate.
2. Return unfinished pulled items to `Open` in the backlog.
3. Move the closed sprint directory to `archive/sprints/sprintNN/` per the doc-drift sprint-close mode.
   Move the local data evidence log beside it (untracked private evidence; [DATA_SAFETY.md](../../DATA_SAFETY.md) owns the lifecycle).
4. Run the [doc-drift skill](../../.agents/skills/engagement-rsvp-doc-drift/SKILL.md)'s sprint-close mode for the documentation close pass.
5. Supporting-file sweep: delete each workspace-root `.superpowers/sdd/<plan-slug>/` ledger whose `plan-path` points into `archive/` (their content's durability is guaranteed by the [daily-close sweep](sprint_workflow.md#daily-close-and-replanning)); remove the sprint's worktrees and lane branches (`git worktree list`, `git branch`) or log the reason each stays (sprint, day and person branches: the skill's finish, `factory branch prune`); clear gitignored debug scratch (`.playwright-mcp/`); record every outcome in the sprint log.

## Reference: carryover and final day

Owner of the [Daily Close](sprint_workflow.md#daily-close-and-replanning) carryover rules.

For unfinished work, present at least two options: carryover with next-day
goal/capacity/dependency impacts, and an alternative approach. The user chooses.
If unavailable, leave affected work pending: do not automatically roll it forward,
pull replacement scope or alter tomorrow's goal. Revise affected owner documents
and obtain approval of changed design/plan before changed work resumes.

At the final day, present unfinished work as next-sprint backlog or another explicit
user-chosen disposition; never invent another day. At sprint close follow AGENTS and
backlog rules. With user approval, also re-base the vision's date-relative horizon
rows (for example "Next sprint — <the next goal-map outcome>") on the new current
sprint. Completing a daily slice does not close its parent B-ID. Independently
deferred follow-ups get new B-IDs with relationships recorded, not duplicated task
text in another backlog.

## Reference: agentic execution detail

Owner of these [AGENTS.md agentic execution](../../AGENTS.md#agentic-execution) rules.

Fix-speed rules (review rounds, not round length, cost the wall time): implementers self-check pins with a temp-copy mutant before reporting —
the report carries the kill matrix, reviewers verify instead of discovering,
so a round trips only on real disagreement; verification edits one tree
(worktree or primary, never both); diff a FAIL against base before "fixing" it
(a pre-existing FAIL is a finding, not a todo); re-dispatch a dead seat at
once.

Unlabelled work: complete code, or 1-2 files with a complete spec, is lite; multi-file
prose-described integration is standard; design judgment or broad codebase understanding
is strong.

Plans carry one `Tier: lite | standard | strong` per task and optional `Depends:` for
ordering. Two or more independent tasks run through project
`parallel-plan-execution` skill (invoke it); a single chain runs superpowers
subagent-driven-development with same routing; any other method needs explicit
user request in-session. The skill guides, never replaces, SDD loop. When
`writing-plans` offers an execution method, offer skill first for multi-task plans;
repo plans name it first in their header.

A deny-missing-paths rejection is no decline: verify real path and retry once
corrected; validate existence before first access.

## Reference: morning planning steps

Owner of the [Each Morning](sprint_workflow.md#each-morning) steps.

1. Follow [Morning planning row](sprint_workflow.md#bounded-context): each day goal traces to the
   sprint goal and fits the principles. Vision and yardsticks are not approved scope;
   technical choices belong in daily design. Surface conflicts, never silently
   replan. Expand task state, candidates, blockers and outcomes only as needed; use
   today's Sprint Team hours ([Standing Rule 1](sprint_workflow.md#standing-rules)) unconfirmed.
2. Propose B-ID slices supporting today's goal, split by named contributor within
   their hours today, in dependency order. Do not use spare time for unrelated easy
   work. Show rough effort, uncertainty and critical-path constraints alongside
   per-contributor and total person-hours.
3. If an item is oversized or blocked, offer tradeoffs (testable slice, approved
   multi-day approach or another relevant item). Let the user choose; do not silently
   dilute acceptance criteria.
4. Use `brainstorming` to establish the daily design from existing approved specs
   where possible. It owns selected B-ID slices and acceptance conditions. Its
   Inherited constraints mark each parent-spec runtime, framework or contract
   constraint touched as implemented, partial or gap against code, not plans; a gap
   gets a task or explicit deferral. Obtain design approval before `writing-plans`.
5. Use `writing-plans` to produce the detailed daily plan. Add the [Daily Plan
   Additions](sprint_workflow_templates.md#daily-plan-additions) — coordination
   table, day-goal walkthrough and Regression Coverage map (a behavior without a
   gate-run case gets a task) — to its standard header/tasks, interfaces and checks;
   list the [Standing Rules](sprint_workflow.md#standing-rules) in Global Constraints. Recommend a
   human work split, safe parallelism, integration owner and execution method
   (the [agentic execution rule](../../AGENTS.md#agentic-execution) binds multi-task plans).
6. Present the revision and split for explicit user approval; until then selection
   is proposed and implementation blocked. Preserve native vs subagent-driven
   execution; do not conflate the human contributors with the agent method.
7. After approval, finalize new sprint pulls, link daily artifacts from the brief,
   and execute only the approved assigned work. Existing sprint-pulled items need
   not be scheduled today. Do not silently free them or treat them as daily commitments.
