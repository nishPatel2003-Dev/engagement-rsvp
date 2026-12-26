---
name: engagement-rsvp-planning-sprint-day
description: "Use when facilitating a engagement-rsvp morning planning session, selecting the active sprint day\u0027s scope, or preparing its design and implementation plan for the sprint team."
---

# Planning a Sprint Day

[The shared workflow](../../../docs/process/sprint_workflow.md) remains authoritative.

## Sequence

0. **Who and branches.** `factory whoami --require lead,approver` exits 0, else stop; only their `day DD design/plan rN` approvals count. Plan on the synced sprint branch with the previous day merged (else the [day-close skill](../engagement-rsvp-day-close/SKILL.md)); [branch-steps.md](references/branch-steps.md).
1. Load the operation's [Bounded Context](../../../docs/process/sprint_workflow.md#bounded-context)
   row, today's artifacts/outcome. Run compact scan —
   `python3 scripts/backlog_scan.py` (`--status/--id`, `--full` by B-ID),
   never the whole backlog. Every day goal must trace to the sprint goal.
   Expand candidates/dependencies by B-ID; load no unrelated history or infer
   completion from a plan.
2. Apply [Standing Rules](../../../docs/process/sprint_workflow.md#standing-rules) to sessions/plans. Confirm day, scope and blockers from the active brief/artifacts. Capacity is the active brief's `## Sprint Team` block: never re-ask it each morning; ask only when the block is absent or the team changes, and treat a mid-sprint team change as a material change (options, user chooses) via the [team-change skill](../engagement-rsvp-team-change/SKILL.md). New information goes through the [intake skill](../engagement-rsvp-intake/SKILL.md) (effective next morning). Verify the design path/revision/approval; on file-map/evidence conflict, pause and ask; never substitute another day's design. Ask unresolved material questions via the harness's question tool.
3. Reuse an applicable approved design without re-discovery. Otherwise invoke installed `brainstorming`, follow design checks, write the workflow's `dayDD_design.md`, present the exact revision, and stop for approval. Status or another revision's approval is not approval. Before presenting, fill Inherited constraints: grep parent specs (brief Scope links) for named runtimes, frameworks and contracts, check against code imports/entry points; gaps get a task, B-ID or brief line.
4. After approval, invoke installed `writing-plans`; keep plan structure, TDD, review/self-check steps. Build `dayDD_plan.md` from the workflow coordination table and Day Card with the required elements in [plan-requirements.md](references/plan-requirements.md). Validate via `python3 scripts/doc_check.py`, never hand count.
5. Assign by ownership/dependencies, not equal hours. Split work by named contributor from the Sprint Team block, using that day's hours. Each task: B-ID/slice, owner (Day Card handle), prerequisites, order/parallelism, evidence-based effort/uncertainty, exclusive files/interfaces, handoff and check; the Day Card names the `Integration owner:` (default: the lead). Unknown estimates stay unknown. Fit capacity; reserve convergence; spot collisions/isolation. Handoffs follow the [contract](../../../docs/process/sprint_workflow.md#execution-and-integration); consumers wait for merged producers.
6. If parallelism is limited, show safe slices, sequential remainder, critical path. Before final assignments, ask whether to retain a sequential plan (one implementer/reviewer), narrow scope (new design and approval), or resequence/defer. Keep assignments pending until chosen; never force even splits or add unrelated work.
7. Data and cloud: read-only discovery needs no permission; writes need separate approval (Standing Rule 2; [plan-requirements.md](references/plan-requirements.md#data-and-cloud)).
8. Humans are not agent-execution modes. Record the user-selected method or `Awaiting choice`; no execution launch. After plan approval only: `factory branch day` opens the day branch (carrying the planning files), commit them there, run `factory branch day [--carry <handle>…]` (carries as the last day close recorded), stop with its branch hand-off. No cloud write or merge implied.

## Output contract

Produce revisioned design/plan artifacts (approved or pending) and a run-of-day summary: per-contributor PC/session tasks, parallel windows, handoffs, convergence owner/check, capacity against the Sprint Team hours, day-goal walkthrough + journey record, regression coverage and blockers.

## Common mistakes

| Mistake | Correction |
|---|---|
| Reusing another day's approval or planning before design approval | Verify the revision; stop at gates. |
| Concurrent edits, assumed interfaces, forced split, or invented estimates | Use exclusive owners, verified handoffs, evidence-based estimates; ask before narrowing/deferring. |
| Treating humans as subagents or plan approval as cloud write/destructive-op permission | Keep execution choice and write authorization separate. |
| Asking daily for capacity or before read-only queries, or deferring Minors | Apply Standing Rules; ask only for writes or missing auth. Superpowers' `minor (deferred)`/parking routes are overridden; only Standing Rule 3's two exits apply. |
| Treating a framework-named adapter, "seam" or close note as runtime proof | Check inherited constraints against code; an unlanded one gets a task, B-ID or brief line. |
