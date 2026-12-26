---
name: engagement-rsvp-sprint-close
description: "Use when closing a engagement-rsvp sprint after its final day close: leftover branches, the closure commit and one gate on the sprint branch, the sprint-to-main pull request a human merges, or the \"finish\" cleanup of merged branches afterwards."
---

# engagement-rsvp Sprint Close

Owners: branches and commands in
[branching.md](../../../docs/process/branching.md); closure steps in the
[sprint-closure reference](../../../docs/process/sprint_workflow_reference.md#reference-sprint-closure).
Detail: [references/close-detail.md](references/close-detail.md).

## Who

A lead or approver: `factory whoami --require lead,approver` exits 0, else stop.

## Close (on the sprint branch)

1. **Preflight.** `git switch sprint-NN-YYYY-MM-DD`, clean, `git pull --ff-only`. The
   final day is closed: every day branch merged into the sprint branch (else stop
   and run the [day-close skill](../engagement-rsvp-day-close/SKILL.md)).
2. **Leftovers.** `factory branch status` lists open pull requests and unmerged or
   parked branches. Per item the user chooses: return to the backlog as `Open`
   (a B-ID naming the branch) or keep for reference. Nothing is merged silently.
3. **Closure** (all on the sprint branch): brief `Closed`; unfinished pulls back
   to `Open`; done B-IDs deleted and cited in the commit and log; the
   [doc-drift skill](../engagement-rsvp-doc-drift/SKILL.md)'s sprint-close mode (archive the
   sprint dir to `archive/sprints/sprintNN` with `scripts/move_paths.py`,
   sweep supporting files); re-base the vision's delivery horizons as an edit the
   user approves. `python3 scripts/doc_check.py`; fix every finding. Commit (subject
   + Provenance / Rulings / Evidence,
   [schema](../../../docs/process/sprint_workflow_templates.md#commits)).
4. **Gate.** ONE full `scripts/gate` on that clean sprint-branch tip in the primary
   checkout: the sprint's evidence, taken before the log is frozen.
5. **Final log entry** with the goal outcome, B-IDs and the gate evidence; the log
   is then frozen. Commit, then `factory branch push`.
6. **Pull request sprint → main** (merge commit):
   `gh pr create --base main --head sprint-NN-YYYY-MM-DD` (or the compare URL).
   Body: goal outcome, B-IDs done / returned / parked, gate evidence, link to the
   frozen log ([template](references/close-detail.md#pull-request-body)).
7. **Stop.** A human reviews and merges it on GitHub with a merge commit. Say:
   "When it is merged, run the engagement-rsvp-sprint-close skill: finish."

No separate review doc: the outcome lives in the final log entry and the PR body.

## Finish (after the human merge)

"Run the engagement-rsvp-sprint-close skill: finish" (or offered by the next
kickoff's preflight): `git switch main`, `git pull --ff-only`, verify the merge:
`factory branch status` (it runs on main) shows the sprint "merged into main",
then run `factory branch prune` and show the list (it repeats that check; an open
sprint's branches are never listed for deletion; kept ones stay). After the user approves that list:
`factory branch prune --yes`. Then say:
"Sprint NN closed. Plan the next sprint with the sprint kickoff."

## Never

- Merge the sprint pull request yourself, push to main, squash or force-push.
- Delete an unmerged or kept branch, or prune before the user approves the list.
- Close without the final gate, or edit the frozen log afterwards.
