# Day Close Detail

> **Owns:** the day-close skill's status reading, merge, conflict and record detail.
> **Read when:** running the day-close skill and a step needs more than SKILL.md gives.

## Reading `factory branch status`

| State | Meaning | Action |
|---|---|---|
| merged | the person branch is the merged side of a merge commit on the day branch | none |
| ready | open pull request into the day branch; CI green, pending or failing shown | merge when the check passes and CI is green |
| not ready | commits but no open pull request | ask the owner: finish and run `factory branch ready`, or carry or park |
| no commits | nothing beyond the day branch | nothing to merge; the branch is deleted at sprint finish |

Without `gh` the pull-request column shows the compare URL; check the pull request
and CI on GitHub by hand and say so in the records.

## Merging

- Merge in dependency order from the plan's Coordination table (producer before
  consumer); after each merge, pull the day branch before the next check.
- Merge commits keep each person's commits and make `factory branch status` and
  `factory branch prune` reliable; a squash would leave the branch "unmerged".
- A conflict: the owner merges the day branch into their person branch
  (`git merge sprint-NN-day-DD`), resolves, re-runs `factory branch ready`; the pull
  request updates. Never resolve on the day branch.
- A failing `factory branch check`: the owner reverts the forbidden change on the
  person branch (findings go in their report instead), then `factory branch ready`.

## Carry or park

Present both options per unfinished branch with their effect on tomorrow's
capacity and the Day Goal Map; the user chooses.

- **Carry:** record "carry <handle>" in the outcome entry; tomorrow's planner runs
  `factory branch day --carry <handle>`, merging the branch into the new one.
- **Park:** a new B-ID (backlog-items skill) names the branch; the branch stays
  until a later sprint pulls the B-ID or the sprint-close leftovers step decides.

## Records

Write them on the day branch only, after the gate: outcome lines (day goal and
regression evidence as separate fields), current blockers, B-IDs from every
contributor report (each report's findings and deferrals; Standing Rules 3 and 4),
the Close checkboxes. The fallback closer (lead or approver) records why the
integration owner did not close.
