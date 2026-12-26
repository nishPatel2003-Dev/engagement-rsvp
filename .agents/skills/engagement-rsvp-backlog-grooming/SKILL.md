---
name: engagement-rsvp-backlog-grooming
description: "Use when reviewing, grooming, cleaning up, re-prioritising or auditing the engagement-rsvp backlog (docs/process/backlog.md): after sprint progress, a direction, plan or scope change, near its size budget, when items may be done, stale, duplicated, misgrouped, bloated or missing a B-ID, or when a sprint is in progress and its brief may not cover every pulled item."
---

# Grooming the engagement-rsvp Backlog

## Overview

Grooming has two phases: an evidence-backed **proposal**, then **apply** only
what the user approved. Each proposed change cites openable evidence (commit, log
row, plan task, file, goal/brief line).

Owners: [docs/process/backlog.md](../../../docs/process/backlog.md) (format, legend, rules),
[AGENTS.md](../../../AGENTS.md#documentation-rules) (history), `docs/process/sprint_workflow.md` (Writing and size, pulls, approvals).
For merges, new B-IDs and row wording use
`engagement-rsvp-backlog-items`.

## Phase 1: Audit (read-only)

Load only the workflow's Bounded Context "Review/groom backlog" row: vision
horizons/principles, Sprint Goal-linked use cases, active brief (Sprint Goal
first), and log/day-plan rows newer than the last grooming entry.
Take the compact scan, never open the whole backlog:
`python3 scripts/backlog_scan.py` (filters `--status Pulled`,
`--id B-NNN`, `--full`; full rows by B-ID). Establish the sprint context,
then run every check:

- Active sprint: the highest `docs/sprintNN/` whose brief `Status:` is not
  `Closed` (doc_check implements this). If none, skip the pulled-coverage
  check and say so; never silently omit it.
- Pulled set and coverage rules: [checks.md](references/checks.md#pulled-set-and-coverage).

Run all goal rows in [checks.md](references/checks.md) against the scan, brief
and log evidence before proposing findings. Lifecycle/history checks cover
every scanned row, regardless of status or recent mentions. Classify each;
expand candidates only. Git is evidence, not backlog content.

## Phase 2: Proposal (the only output before approval)

1. One line: doc check summary (`doc check: N FAIL, M WARN, K legacy`), row
   count, Pulled-status count and `n/m pulled covered`. List core brief IDs
   separately as sync findings.
2. Findings table:
   `| # | Goal | B-IDs | Evidence | Proposed change | Class |`.
   Class = **mechanical** (legend/status vocabulary, Pulled-column sync,
   dangling IDs, glyph repair) or **material** (delete, merge, move, priority
   or timing change, re-scope, rewording, un-pull, brief edit, new B-ID).
3. Evidence gaps: findings you could not prove, stated as unknown.
4. Ask through the harness's interactive question tool: approve the mechanical batch (yes/no) and a
   multi-select of material findings by #.
5. Deletion/merge findings include an ID sweep ([checks.md](references/checks.md#deletion-sweep-and-apply-verification)).

Then stop and wait. Unattended runs: [checks.md](references/checks.md#handoff-and-unattended-runs).

## Phase 3: Apply

- Apply only the selected findings, verbatim to the proposal, after the [handoff recheck](references/checks.md#handoff-and-unattended-runs).
- Done Pulled rows: delete now only if the user selected that; otherwise
  they stay unchanged until sprint close. Progress notes go to the sprint
  log, never into Item or Related cells.
- For approved deletions and merges, complete the proposal's reference sweep;
  remove or repoint stale IDs in current files, not history.
- Edit only files named in approved findings; preserve UTF-8 (no BOM) and line
  endings.
- Verify per [checks.md](references/checks.md#deletion-sweep-and-apply-verification) and put the `doc_check.py` summary in the report.
- Append one row to active `sprintNN_log.md` listing each change and its
  B-IDs; include deleted and merged IDs.
- Commit `docs(backlog): groom <scope>`; body: each finding, evidence, user's
  ruling, doc check summary, and "no code changed".
- Report what was applied, what was declined, and anything unverified.

## Red Flags: stop and return to Phase 2

| Thought | Reality |
|---|---|
| "The user asked for grooming, so that's approval" | The request authorizes the audit. Changes need rulings on the proposal |
| "I'll list my questions after committing" | Questions after a commit are a rewrite the user must undo |
| "The user/lead said it's done" | A statement is a premise. Cite repo evidence or list it as an evidence gap |
| "Just tightening prose, scope unchanged" | Rewording is material. Anchors and data sources must survive |
| "Urgent, no time to ask" | The proposal is one message. Urgency does not change the gate |
| "Top priority" / "(top)" | Use legend values only. Put rationale in the commit body |
| "While I'm here, fix the brief/vision doc" | Edit another file only when an approved finding names it |
| "Every pulled ID appears somewhere in the brief" | Daily File Map, Out of scope, history and deferred sub-scope are not coverage. Require a scope-bearing anchor for the current-sprint slice |
| "No active sprint, so nothing to check" | Only when no brief `Status:` is non-`Closed`. State the skip in the proposal |
