---
name: engagement-rsvp-team-change
description: "Use when someone joins or leaves the engagement-rsvp project or the current sprint, or a contributor\u0027s hours or role change: updates the contributor pool with `factory team` and, mid-sprint, the brief\u0027s Sprint Team block under Standing Rule 1."
---

# engagement-rsvp Team Change

Owners: the pool is `[[team.contributors]]` in `factory.toml` (edit it only with
`factory team`); sprint capacity is the active brief's `## Sprint Team` block;
[Standing Rule 1](../../../docs/process/sprint_workflow.md#standing-rules) makes a
mid-sprint team change material. Never re-ask capacity each morning.

## Steps

1. **Confirm the change in plain words.** Who (name, GitHub handle), what (joins,
   leaves, hours, role), from which sprint day, how many hours per day. Run
   `factory team list` to see the pool and the active Sprint Team. Ask only what is
   missing.
2. **Pool change.** Not in the pool yet: show the exact command first, e.g.
   `factory team add --name "Alex Smith" --github asmith --role developer --hours 6`,
   and run it only after the user approves. Role or usual hours change:
   `factory team set --github <handle> [--role R] [--hours X | --clear-hours]`.
   Leaving the project: set their remaining Sprint Team hours to 0 (step 4) and run
   `factory team remove --github <handle>` after sprint close; it refuses while the
   active Sprint Team names them. Never use `--force` (doc_check would FAIL).
3. **Between sprints** (no active brief, or a Draft one): stop after the pool change
   and point to the next sprint kickoff, which records the Sprint Team.
4. **Mid-sprint: apply Standing Rule 1.** Present, in one message:
   - the proposed Sprint Team revision with a new revision ID per
     [Approval Identity](../../../docs/process/sprint_workflow_templates.md#approval-identity)
     (e.g. `sprint team r1`, never reused): a joiner gets a new row with `0` for days already passed; a leaver
     keeps their row with `0` from their last day on; hours changes edit only
     remaining days;
   - at least two options for the capacity change against the brief's Day Goal
     Map and the backlog (`python3 scripts/backlog_scan.py`), e.g. pull a backlog
     item by B-ID, split an item across contributors, keep scope and reduce risk
     (more review or test time), or for a leaver defer/descope named goals;
   - what each option changes (days, B-IDs, owners).
   Wait for explicit approval of both the table revision and one option. Never
   re-plan silently.
5. **Apply the approved revision.** Edit only the brief's `## Sprint Team` block
   (and the brief lines the chosen option names: pulls per the backlog skill).
   Append a sprint-log entry with the date, `Sprint Team change`, old → new
   rows/hours, options offered, the user's decision and rationale. Daily designs
   and plans change only through the planning-sprint-day skill's approval flow;
   tell the user which day plan the change affects.
6. **Verify.** Run `python3 scripts/doc_check.py --only sprint_team`, then the full
   `python3 scripts/doc_check.py`; fix every finding.
7. **Propose a commit** (do not commit without the user's go): subject plus
   Provenance / Rulings / Evidence per the
   [commit schema](../../../docs/process/sprint_workflow_templates.md#commits),
   listing `factory.toml`, the brief and the log, and the doc_check result.

## Never

- Edit `factory.toml` contributors by hand, or run `factory team` before approval.
- Change hours for days already passed, or delete a leaver's row mid-sprint.
- Remove a handle the active Sprint Team still names (doc_check FAILs).
