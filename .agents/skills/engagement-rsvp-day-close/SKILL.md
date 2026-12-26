---
name: engagement-rsvp-day-close
description: "Use when closing a engagement-rsvp sprint day: merging the day\u0027s ready person-branch pull requests into the day branch, deciding carry or park for unfinished branches, running the day\u0027s one gate, recording the day and merging the day branch into the sprint branch."
---

# engagement-rsvp Day Close

Owners: branch names, the shared-file rule and commands are in
[branching.md](../../../docs/process/branching.md); the close sequence, gate
policy and exceptions in the
[workflow reference](../../../docs/process/sprint_workflow_reference.md#close-sequence).
Detail: [references/close-detail.md](references/close-detail.md).

## Who

The integration owner named in today's plan (`Integration owner:` in the Day Card);
fallback a lead or approver, recorded in the sprint log. Run `factory whoami` and
compare; anyone else stops here. Only that person merges, records and pushes.

## Ready signal

Each contributor finishes on their person branch with `factory branch ready`
(check, push, a non-draft pull request into the day branch). No pull request means
not ready.

## Steps

1. **Preflight.** `git switch sprint-NN-day-DD`, clean tree, `git pull --ff-only`.
   Run `factory branch status`: every person branch is merged, ready (pull request
   and CI), not ready or no commits.
2. **Merge each ready pull request**, one at a time: `factory branch check --base
   sprint-NN-day-DD` on the person branch (or its CI result) and green CI, then
   merge with a **merge commit, never squash** (`gh pr merge <n> --merge`, or the
   GitHub button). A conflict is resolved on the person branch with its owner,
   never on the day branch; then re-run the check.
3. **Unfinished branches** (not ready, failing check or CI): per branch the user
   chooses, never automatic: **carry** (a later planner runs `factory branch day
   --carry <handle>` on a day the person has hours) or **park** as a B-ID with the backlog-items skill (branch kept,
   cited in the row). Record each choice.
4. **On the merged day branch** (`git pull --ff-only`): the plan's Day-Objective
   Manual Check (walkthrough), then ONE full `scripts/gate` in the primary checkout,
   the day's regression evidence, per the close sequence and its exceptions.
5. **Records** (only here, by you): sprint-log outcome lines, brief current
   blockers, Standing Rule 3 `P1` B-IDs and Standing Rule 4 B-IDs from the
   contributors' reports, the plan's Close checkboxes. Run
   `python3 scripts/doc_check.py`; fix every finding.
6. **Commit** (subject + Provenance / Rulings / Evidence,
   [schema](../../../docs/process/sprint_workflow_templates.md#commits)), then
   `factory branch push`.
7. **Day → sprint.** Open the pull request `sprint-NN-day-DD` → the sprint branch
   (`gh pr create --base <sprint branch> --head sprint-NN-day-DD`, or the compare
   URL); after CI is green merge it with a merge commit.
8. **Hand-off.** Not the final day: "Day DD closed. Tomorrow, run the
   [planning-sprint-day skill](../engagement-rsvp-planning-sprint-day/SKILL.md)"
   naming any carries. Final day: hand off to the
   [sprint-close skill](../engagement-rsvp-sprint-close/SKILL.md).

## Never

- Squash, rebase or force-push; push to main; merge a branch whose check fails.
- Edit the brief, log, backlog or vision on a person branch, or let others do it.
- Carry or park without the user's choice, or delete an unfinished branch.
- Run the gate on a worktree or before the walkthrough, or run it twice for evidence.
