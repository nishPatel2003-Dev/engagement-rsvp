# Morning Branch Steps

> **Owns:** the planning-sprint-day skill's branch preflight and person-branch hand-off detail.
> **Read when:** running morning planning on the sprint branch flow ([branching.md](../../../../docs/process/branching.md)).

## Preflight

1. `factory whoami --require lead,approver`: exit 2 stops the session's approvals
   (anyone may still take part in the discussion).
2. `git switch sprint-NN-YYYY-MM-DD`, clean tree, `git pull --ff-only`.
3. The previous day branch is merged into the sprint branch; if not, stop and run
   the [day-close skill](../../engagement-rsvp-day-close/SKILL.md).
4. Rare: main moved since the sprint started (`factory branch day` warns). Show
   `git log sprint-NN-YYYY-MM-DD..origin/main`; with the user's approval merge
   `origin/main` into the sprint branch (merge commit) and `factory branch push`.
5. Write today's design and plan on the sprint branch, uncommitted; nothing else
   may be dirty.

## After plan approval

1. `factory branch day` opens `sprint-NN-day-DD`, carrying only today's design
   and plan, the brief, the sprint log and the backlog (anything else is refused).
   Commit them there (commit schema). An abandoned session's unpushed day branch:
   delete it (`git branch -D sprint-NN-day-DD`) before opening it again.
2. `factory branch day [--carry <handle>…]` refuses until today's plan is committed,
   then cuts one person branch per contributor with hours today in the brief's
   Sprint Team, merges each carried person's latest unmerged earlier branch into
   their new one, and pushes the day and person branches.
3. Hand-off: show the printed table (handle, branch, hours, carried). Remind
   everyone: work only on your person branch; agent lanes branch from and merge
   back into it; tick only your own task checkboxes; brief, log, backlog and
   vision change only at day close; finish with `factory branch ready`.
