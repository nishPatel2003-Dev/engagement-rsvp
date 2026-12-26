# Sprint Branching

> **Owns:** branch names and lifecycle, the shared-file rule, the push guard and the recommended branch-protection ruleset; the `factory branch` command contract.
> **Read when:** starting a sprint, cutting or merging day and person branches, a push or `factory branch check` is refused, or a repo admin sets branch protection. The [sprint-close skill](../../.agents/skills/engagement-rsvp-sprint-close/SKILL.md), [day-close skill](../../.agents/skills/engagement-rsvp-day-close/SKILL.md) and [planning-sprint-day skill](../../.agents/skills/engagement-rsvp-planning-sprint-day/SKILL.md) own the steps.

Sprint work never happens on main and nobody keeps a private copy of the factory:
the sprint lives on its own branch tree and main changes once per sprint, through
one pull request a human merges.

## Branch names

Flat names (git cannot hold both `a` and `a/b`), ISO dates, lowercase GitHub handles.

| Level | Name | Cut from | Created by | Merges into |
|---|---|---|---|---|
| Sprint | `sprint-NN-YYYY-MM-DD` (the first day's date) | main | sprint kickoff, after `sprint design rN` approval: `factory branch sprint --first-day YYYY-MM-DD` | main, once, at sprint close, by pull request a human merges |
| Day | `sprint-NN-day-DD` | the sprint branch | morning planning, after `day DD plan rN` approval: `factory branch day` | the sprint branch at day close, by pull request |
| Person | `sprint-NN-day-DD-<handle>` | the day branch | morning planning, for everyone with Sprint Team hours that day | the day branch at day close, by pull request |

`NN` is the next sprint number after every used one (sprint dirs whose brief is not
Draft, `archive/sprints/sprintNN`, existing branches); a Draft brief's
number is reused. Agent lanes (worktrees) branch from and merge back into the
person's branch, never main. Every merge is a merge commit, never a squash. A
sprint is closed once its branch is the merged side of a merge commit on main.

## Lifecycle

1. **Sprint start** (lead or approver): the draft brief stays in the chat until
   `sprint design rN` is approved. Preflight on main (clean, equal to
   `origin/main`, no open sprint branch, no active brief on main, `factory doctor`
   GREEN), then `factory branch sprint --first-day YYYY-MM-DD`: it cuts and pushes the
   sprint branch and, when `docs/sprintNN/` is missing (every sprint after the first),
   creates it from the template brief and log. The approved brief (Active, Sprint
   Team, Day Goal Map) and the sprint-start log entry are written and committed on
   the sprint branch, pushed with `factory branch push`.
2. **Each morning** (lead or approver): on the synced sprint branch, with the
   previous day branch merged, planning writes today's design and plan. After plan
   approval, `factory branch day` opens `sprint-NN-day-DD`, carrying only the
   uncommitted planning files (today's design and plan, brief, sprint log,
   backlog). Commit them there, then run `factory branch day [--carry <handle>…]`
   again: it refuses until today's `dayDD_plan.md` is committed, then cuts and
   pushes one person branch per contributor with hours that day. `--carry` merges
   that person's latest unmerged earlier branch of the sprint into their new one
   (carry needs hours on the new day; otherwise carry later or park).
3. **During the day**: everyone works on their own person branch only; when done,
   `factory branch ready` runs the check, pushes and opens the pull request into the
   day branch.
4. **Day close** (the plan's integration owner): merges ready person pull requests,
   runs the gate on the merged day branch, records the day, `factory branch push`,
   then merges the day branch into the sprint branch by pull request.
5. **Sprint close** (lead or approver): one gate on the sprint branch, the closure
   commit with its evidence, then the pull request sprint → main; a human reviews
   and merges it on GitHub. Afterwards, on main, "finish" checks the merge
   (`factory branch status`) and deletes the merged branches
   (`factory branch prune --yes`); parked branches stay.

A sprint that started the old way (its brief Active on main, no sprint branch)
finishes the old way; the branch flow starts at the next sprint.

## Shared-file rule

`factory branch check` (also run by `factory branch ready` and by CI on pull
requests from person branches) compares a person branch with its day branch
(`origin/sprint-NN-day-DD` first):

- Plans (`dayDD_plan.md` of this sprint, today's or an earlier day's for carried
  work): only checkbox lines of your own tasks change, ticked in the task's commit
  ([Standing Rule 5](sprint_workflow.md#standing-rules)). A checkbox belongs to the
  nearest task heading above it (deeper sub-headings stay inside the task); the
  task's owner is the contributor cell of its Day Card line
  `- <ID> | <handle or pool name> | [<heading>](#<anchor>)`, read from the day
  branch, so a person branch cannot re-assign a task. Checkboxes outside a task
  (the Close list) are the integration owner's. Any other plan edit FAILs.
- Brief, sprint log, other sprint docs, backlog and vision: nobody on a person
  branch (FAIL). The integration owner edits them on the day branch at day close; a
  new finding goes in your report and becomes a B-ID at close
  ([Standing Rule 4](sprint_workflow.md#standing-rules)).
- Code and tests: the task owner's. A changed file outside the `Files:` lists of
  your own tasks in the sprint's plans (code spans on the `Files:` line and the
  bullets under it; a path ending in `/` covers its folder) is a WARN, not a
  failure: confirm it is yours or agree it with its owner.

## Push guard

The pre-push hook (`git config core.hooksPath scripts/hooks`) runs
`scripts/branch_guard.py pre-push`:

- **main:** refused while a sprint is open: an unmerged `sprint-NN-YYYY-MM-DD`
  branch on the remote being pushed to, read live (`git ls-remote`). A sprint counts
  as closed only when this clone can see its merge into the remote's main (else
  `git fetch` first); if the remote cannot be read, the hook prints a NOTE and uses
  the last fetch. Before the first sprint, between sprints
  and in a repo whose old-style sprint runs on main (no sprint branch), main pushes
  go through: the install, bootstrap and between-sprint commits land there.
- **Sprint and day branches:** refused unless a `factory branch` command (`sprint`,
  `day`, `push`, `prune`, which check the role first) sets the
  `FACTORY_BRANCH_PUSH=1` marker.
- **Person branches:** push freely.

It is convention strength: `git push --no-verify` or setting the marker by hand
bypasses it, so a ruleset is the real guard. `factory branch push` pushes the
current sprint or day branch for today's integration owner (day branch only), a
lead or an approver; it never force-pushes.

## Branch protection

The factory never changes repository settings. Suggested GitHub ruleset for a
repo admin (Settings → Rules → Rulesets); the exact patterns and options are to be
checked by the admin in the GitHub UI, not verified here:

- **main:** target the default branch; require a pull request before merging
  (with at least one approval and, ideally, the `gate-fast` and `commit-bodies`
  status checks); block force pushes and deletions.
- **Sprint and day branches** (`sprint-*`): block force pushes and deletions only.
  Do not require pull requests: the flow pushes the sprint-start, plan, day-close
  and sprint-close commits directly through `factory branch` commands. Because
  `sprint-*` also matches person branches, exclude them (an exclude pattern such as
  `sprint-*-day-*-*`) so `factory branch prune` can delete them after the sprint.
  Blocked deletion also stops `factory branch prune --yes` from deleting closed
  sprint and day branches on GitHub: add leads as bypass actors, or delete those
  branches in the GitHub UI after the finish.
- **Person branches:** unrestricted.

Classic branch protection rules cannot exclude a pattern; use a ruleset.

## Commands

All commands never prompt, refuse a dirty tree, never force-push, never push to
main and never delete an unmerged branch. `gh` is optional: without it (or not
logged in) pull-request steps print the GitHub compare URL; `factory doctor`
reports gh.

| Command | Who | Does |
|---|---|---|
| `factory whoami [--require lead,approver]` | anyone | handle (gh, `git config github.user`, `FACTORY_USER`) and role |
| `factory branch sprint --first-day YYYY-MM-DD` | lead, approver | cut and push the sprint branch from main; create `docs/sprintNN/` from the template when missing |
| `factory branch day [--carry <handle>…]` | lead, approver | open the day branch; cut and push person branches |
| `factory branch check [--base <branch>]` | person | shared-file rule on the person branch |
| `factory branch ready` | person | check, push, pull request into the day branch |
| `factory branch status` | anyone | per sprint: merged into main or open; day and person branches: merged, ready, not ready, no commits; PR and CI. On main it lists every sprint |
| `factory branch push` | integration owner, lead, approver | push the current sprint or day branch |
| `factory branch prune [--yes]` | lead, approver for `--yes` | on main: list closed sprints' merged branches (open sprints are kept whole); delete them with `--yes` |
