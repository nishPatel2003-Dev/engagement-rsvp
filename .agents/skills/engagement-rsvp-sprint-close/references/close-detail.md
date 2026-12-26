# Sprint Close Detail

> **Owns:** the sprint-close skill's leftover handling, pull-request body and finish detail.
> **Read when:** running the sprint-close skill and a step needs more than SKILL.md gives.

## Leftovers

`factory branch status` on the sprint branch lists every day and person branch of
the sprint. Anything not "merged" (and not "no commits") is a leftover: an open
pull request, a not-ready branch, a branch parked at a day close. For each, show
the branch, its B-ID if parked, and the two options:

- **Return to the backlog:** the B-ID (new, or the parked one) goes to `Open` with
  the branch name in the row, so a later sprint can carry the work; close the open
  pull request unmerged with a comment naming the B-ID.
- **Keep for reference:** the branch stays and is listed as kept in the final log
  entry; `factory branch prune` never deletes it while it is unmerged.

Never merge a leftover into the sprint branch at close.

## Closure commit, gate, final entry

1. One closure commit on the sprint branch, by the rules of the sprint-closure
   reference: the brief `Closed`, backlog returns and deletions, the archive move,
   the doc-drift sprint-close pass and the approved vision re-base.
2. One full gate on that clean tip. If it finds a regression, stop and present
   options (fix with a focused failing case in a commit on the sprint branch, then
   the corrective run per the close exceptions; or return the work to the
   backlog); the user chooses.
3. The final log entry (goal outcome, B-IDs done / returned / parked, kept
   branches, the gate's revision, verdict, counts and skips), committed; the log is
   then frozen and the same evidence goes in the pull-request body.

## Pull request body

```markdown
## Sprint NN outcome
Goal: <sprint goal> — <met / partly met / not met, one line of evidence>
Done B-IDs: <list>; returned to Open: <list>; parked or kept branches: <list>
Gate: `scripts/gate` <verdict> on <revision>, <counts and skips>
Log: <link to the frozen sprint log in the archive>
Merge with a merge commit; then run the sprint-close skill: finish.
```

## Finish

Run on main after the human merge. `factory branch prune` lists merged sprint,
day and person branches (local and on origin) and the kept, unmerged ones;
nothing is deleted. Show the list; after the user approves it, `factory branch
prune --yes` (a lead or approver) deletes the merged ones locally and on origin.
Remove the sprint's worktrees (`git worktree list`) with the user's consent. The
next sprint kickoff refuses to start while the sprint branch is unmerged, and
offers this finish while merged branches remain.
