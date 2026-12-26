---
name: parallel-plan-execution
description: Use when executing an implementation plan whose task graph has two or more independent tasks — runs subagent-driven plan execution in dependency waves of parallel per-worktree implementers with per-task tier routing, guiding (never replacing) superpowers:subagent-driven-development.
---

# Parallel Plan Execution

Execute an implementation plan in dependency waves of parallel subagent
implementers. This skill is an execution-optimization layer on the
superpowers scaffold, not a replacement: **superpowers:subagent-driven-development**
(SDD) keeps its role — its plan workspace, ledger, brief/report contracts,
review gates, fix loop and final whole-branch review are the discipline this
skill runs — and `using-superpowers` routing, brainstorming,
`writing-plans` and verification are unchanged. Only SDD's sequential task loop is superseded
— it becomes waves, with its single-shell helper mechanics generalized into
bash mechanics (below).

**Command discipline.** Run every controller command from the main repo
root (implementers and fix loops work inside their task worktree);
reach the task worktrees and the integrate checkout with `git -C`. The
plan workspace is git-ignored scratch that exists only in the main
checkout — task worktrees never materialize `.superpowers` — and a
recorded range `BASE..HEAD` resolves from whichever worktree holds the
commits.

**Session model = orchestrator.** You build the graph, schedule waves,
write briefs, adjudicate reviews, rule, and merge. Every dispatched worker
seat is a named agent type — never the session model. Sanctioned types:
`coder-lite`, `coder`, `coder-strong`, `general`, `researcher`,
`reviewer-lite`, `reviewer`, `reviewer-strong`.

## Shell

All mechanics use bash (macOS/Linux; Git Bash or WSL on Windows). The stock
SDD helper scripts are the canonical mechanics, used as stock SDD documents
them. They live in the installed `superpowers:subagent-driven-development`
skill's `scripts/` directory; define the per-run prefix once — each
station's fence below assumes it:

Run the **Bash lookup** in [references/superpowers-lookup.md](references/superpowers-lookup.md)
from the main repo root; it sets `SDD`.

If it prints "Superpowers not found", **stop**: do not continue the plan. Report to
the user "Superpowers not found at .agents/skills (vendored; run
`factory superpowers sync`); run `factory doctor`" and wait.

Per Command discipline, invoke them from the main repo root.

## When to use

An implementation plan whose task graph (built below) has **two or more
independent tasks**. Build the graph before deciding: a single
dependency chain degrades to SDD-sequential — SDD's normal
single-worktree task loop — with the tier routing below still applied
either way.

## Setup

1. **Workspace + ledger.** One git-ignored workspace per plan:
   `<repo-root>/.superpowers/sdd/<plan-slug>/` (plan file `foo.md` →
   `<plan-slug>` is `foo`), holding ledger, briefs, reports and review
   packages. Each workspace is owned by exactly one plan via its
   `<workspace>/plan-path` marker (the plan's repo-relative path,
   absolute outside the repo): adopt the `<plan-slug>` workspace when the
   marker is absent or names this plan; on a same-slug collision use
   `<plan-slug>-<parent-dir>`, then `-2`, `-3` … until the marker is
   absent or matches.

   Run this before anything else —

   ```bash
   bash "$SDD/sdd-workspace" PLAN_FILE
   ```

   It creates and prints the workspace (the rules above built in).

   An existing `<workspace>/progress.md` means a resume: read SDD's
   **references/resuming.md**. Otherwise create the ledger; its first
   line is `# SDD ledger — plan: <plan file path>`.
2. **Read the plan and, when it names one, the spec.** Per SDD: note the
   context and Global Constraints, create a todo per task; the spec
   outranks the plan on conflict; an unreachable spec gets a ledger note,
   and rulings made without one are provisional.
3. **Pre-flight conflict scan** per SDD's **references/preflight.md**; its
   table and rulings go in the ledger.
4. **Integration branch.** Isolate per the stock
   `superpowers:using-git-worktrees` (never implement on main/master),
   then create and check out `<plan-slug>/integrate` in that worktree,
   reached with `git -C`:

   ```
   git -C '<integrate worktree>' switch -c '<plan-slug>/integrate'
   ```

   Record `git -C '<integrate worktree>' rev-parse HEAD` now: wave 1's
   wave-base and the final whole-branch review BASE.

## Graph build

One node per plan task. Add an edge A→B when either holds:

- **B consumes A's Interfaces products** — a function, schema, artifact
  or path A's brief lists under its Interfaces block that B's brief uses;
  or
- **B modifies files A creates** — match their Files blocks, with paths
  normalized first (repo-root-relative, forward separators, case-folded)
  so one file spelled two ways still collides.

Planner `Depends:` lines are optional and additive: each adds an edge the
interface scan misses. Ledger the edge set with the reason for each edge.

## Wave scheduling

1. **Kahn layers:** wave 1 = tasks with no incoming edges; each later
   wave = tasks whose predecessors complete in earlier waves. A cycle is
   a plan defect: ledger it, break the edge by ruling (run the coupled
   tasks sequentially, or merge them), continue.
2. **Sub-waves for disjointness:** within a Kahn layer, split further into
   sub-waves so each wave's members are **pairwise file-disjoint** — two
   tasks touching the same file never run concurrently, and adjacent
   sub-waves run one after another. A layer larger than the ceiling also
   becomes consecutive sub-waves.
3. **Parallel ceiling: 3 concurrent implementers** — a default, tuned
   live by ledger ruling.

Ledger the schedule before dispatch: wave number, membership, sub-wave
splits, wave-base commit, ceiling, and every ruling that shaped it.

## Per wave

**Wave-base:** `<plan-slug>/integrate` HEAD at wave start
(`git -C '<integrate worktree>' rev-parse HEAD`). Record it per task
before dispatch — its branch point and review BASE.

**Worktrees:** stock `.worktrees/` convention at the repo root (not a new
directory name); run the stock `using-git-worktrees` ignore check on first
worktree use in any repo whose root `.gitignore` does not already cover
`.worktrees/`. Per task:

```
git worktree add '.worktrees/<plan-slug>/task-<N>' -b '<plan-slug>/task-<N>' <wave-base>
```

The worktree is a full checkout. In a very large monorepo a sparse cone
over the needed directories is allowed by ledger ruling
(`git worktree add --no-checkout`, then `git sparse-checkout set --cone`,
then `git checkout`); a task needing out-of-cone files widens it with
`git -C '.worktrees/<plan-slug>/task-<N>' sparse-checkout disable`.

Then, from the main repo root, link any configured shared directories into
the lane (the `[lanes] links` list in `factory.toml`; empty by default,
in which case this is a no-op):

```
python scripts/lane_bootstrap.py setup '.worktrees/<plan-slug>/task-<N>'
```

An existing link must already point at the primary's copy (else teardown
first); a real directory is refused.

**Path spelling.** Plan and brief paths are repo-root-relative and the
worktree root is the repo root, so every path in the dispatch is
worktree-relative with no extra prefix.

A leftover `<plan-slug>/task-<N>` branch from a crashed wave makes
`git worktree add -b` fail loudly; recover per SDD's
**references/resuming.md** — reuse the branch or re-name it by ruling.

**Dispatch — all wave members in ONE message** (up to the ceiling), one
implementer per task from SDD's **implementer-prompt.md**, each dispatch
composed per SDD's rules plus:

- `Work from: <repo-root>/.worktrees/<plan-slug>/task-<N>` — first line;
  all paths in the dispatch are worktree-relative (see Path spelling above).
- The brief `<workspace>/task-<N>-brief.md`, introduced as
  "read this first — it is your requirements, with the exact values to
  use verbatim" — a fence-aware, heading-delimited section extraction
  (the task's own `Task <N>` heading through the next `Task` heading,
  fenced blocks respected), failing loudly when the task is not found:

  ```bash
  bash "$SDD/task-brief" PLAN_FILE <N>
  ```

  writes the brief to its default path and prints the path.

- Interfaces and decisions from completed tasks that the brief cannot
  know — exact values verbatim, no pasted history.
- The report path `<workspace>/task-<N>-report.md` and the report contract.
- The agent type per tier routing below, recorded from the dispatch
  result — fix-loop rounds 1–3 resume that agent.

Concurrent implementers supersede SDD's "never dispatch implementers in
parallel" rule only because isolation holds per-worktree **and** waves are
pairwise file-disjoint — drop either and the parallelism goes.

**While they run:** continuous execution, rulings-not-stalls, bounded
waits and child reconciliation per SDD — between waits, post one status
line, list live children, and chase any that finished without reporting.
No pause between tasks or waves.

**Reviews:** as reports land, dispatch the task reviewers concurrently —
one message, one reviewer per completed task, from SDD's
**task-reviewer-prompt.md**, with the standard three inputs (brief file,
report file, review package) plus the binding Global Constraints verbatim.
Per-worktree review package: BASE = the recorded branch point (never
`HEAD~1`, which truncates multi-commit tasks), HEAD = the worktree HEAD.
Both paths guard the range before any capture or write: `git merge-base
--is-ancestor <BASE> <HEAD>` must succeed and `git rev-list --count
<BASE>..<HEAD>` exceed zero. Write one file per range — a re-review after fixes
gets its own fresh file — into the workspace, named
`review-<base7>..<head7>.diff`:

```bash
bash "$SDD/review-package" PLAN_FILE <BASE> <HEAD>
```

writes the package to its per-range default path, printing the path;
the range guards above are built in.

Reviewer guidance per SDD: no pre-judging ("do not flag" directives are
forbidden), no open-ended directives without a concrete task-specific
reason. Report
statuses other than DONE follow SDD's **references/handling-reports.md**
every time; "cannot verify from diff" items follow its
**references/cannot-verify.md** before the task may be called complete.

**Fix loops** run inside the task's worktree per SDD's
**references/fix-loop.md** — read it before every round — with fix-all and
the tier ladder below replacing its park-at-cap exits. Re-reviews are
scoped to the fix diff per SDD's **re-review-prompt.md**. Reviews get the
diff package and the fixer's test output, run focused tests only (never a
full suite) within ~60 calls, and report what stayed unverified.

## Tier routing

Binds every dispatched worker — wave members, degrade-mode tasks, and any
ad-hoc work. Plan `Tier: lite | standard | strong` labels are the default
seat; an unlabeled plan task or ad-hoc dispatch routes by the same row's
signal:

| Seat and signal | Implementer | Task review |
|---|---|---|
| lite — `Tier: lite`, complete code in the task text, or 1–2 files with a complete spec | `coder-lite` | `reviewer-lite` |
| standard — `Tier: standard`, multi-file prose-described integration | `coder` | `reviewer` |
| strong — `Tier: strong`, design judgment or broad codebase understanding | `coder-strong` | `reviewer-strong` |

- **Reviews mirror the tier, plus diff risk:** a lite task never gets a
  strong reviewer; a concurrency-sensitive diff on a standard task can
  escalate to `reviewer-strong` with a ruling.
- **The controller may overrule any default** — every off-label dispatch
  carries a ledger line `Ruling: <choice> — <why> — <cost if wrong>`.
- **Fix-loop escalation through the ladder:** rounds 1–3 resume the same
  agent; rounds 4–5 re-dispatch one rung up (`coder-lite` → `coder` →
  `coder-strong`), the reviewer following the new tier. The loop never
  ends on an open finding — see fix-all. There is no rung above
  `coder-strong`: later rounds stay at the top rung with a fresh
  implementer and a ledger ruling on the framing; escalation beyond it
  is a user stop.
- **Ad-hoc seats:** recon → `researcher`; command chores → `general`.

## Lane verification

The single owner of lane verification rules; every plan lane obeys it.

1. **Focused only.** In a lane, from the lane's root, run only the focused
   test files plus the owning unit's `test` command scoped to the changed
   source files, with parallel workers capped to 2 where the runner
   supports it; never the unit's full suite, never `scripts/gate`, never a
   dependency reinstall. Units configured for this project:
   - none configured in `factory.toml`; use the project's own documented test commands.
   Shared directories come from `lane_bootstrap.py setup` (`[lanes] links`).
2. **Capture, never tail.** `<command> > "$log" 2>&1` (never pipe to `tail`).
   Re-read a captured log with `grep` instead of rerunning the command.
3. **Timeouts.** Full suites and gate runs use a timeout of 1,800,000 ms
   or `background: true`, and are awaited — never relaunched while
   running.
4. **Integration.** The controller runs every unit's full test suite once
   per wave at integration.
5. **Override line.** Every dispatch carries a `Verification override:`
   line restating rules 1–3; it outranks SDD's implementer prompt ("run
   the full suite once before committing").

## Fix-all

Every review finding — any severity, Minor and NIT included — is fixed in
this same session, inside the task's worktree, by the implementer it
names. A finding has exactly three exits, and no others: a **completed fix**
verified per the host's ladder (Standing Rule 3; else the scoped
re-review), or a **ledgered ruling with evidence
that the finding is wrong**, or an explicitly recorded unmakeable fix (needs
user approval, a cloud write, another developer's file, or a design change).
"Explicitly recorded" means written into the host's tracking system before
the task closes: in repo work, a P1 backlog B-ID citing the finding
and its blocker (Standing Rule 3); in a host with no backlog, a dated ledger
entry that the finish message repeats verbatim. No parked findings, no
deferred findings, no silent discards — this replaces SDD's park-at-cap.

## Wave merge-in

After all wave tasks are review-clean:

1. Merge the task branches **sequentially** into
   `<plan-slug>/integrate`, in the recorded order, one at a time via the
   integrate checkout (`git -C '<integrate worktree>' merge
   '<plan-slug>/task-<N>'`).
2. **Every conflict resolves with a ledger ruling** — both sides' intent,
   your resolution, the cost if wrong. Stop-and-ask only when both
   sides' intent is undecidable; everything else is ruled and recorded.
   Task and merge commit messages follow the host repo's commit schema
   where it has one — the plan's approval is the authorization for this
   plan's task and merge commits.
3. **Integration verification:** run the plan's stated suite plus every
   unit's full test suite once against integrate HEAD (where the plan is
   silent, the host repo's focused-verification convention). Ledger the
   result against the merge commit. Red blocks the plan: fix through the
   ruling-named task's seat, re-merge, re-verify.
4. **Only after green does the next wave branch** — the new wave-base is
   the verified integrate HEAD.

## Ledger additions

SDD's ledger discipline applies unchanged (the ledger, not memory, is the
recovery map; after compaction trust it and `git log`). Add:

- **Per task:** tier label; agent types dispatched; worktree; branch;
  base..head range; review verdicts; merge commit; integration result.
- **Per wave:** the schedule (membership, sub-waves, wave-base, ceiling)
  and its rulings.

## Final

When the last wave is merged and green:

1. **Remote sync before review.** Fetch the host's remote (`git fetch
   <remote>`), then merge the upstream tracking branch into
   `<plan-slug>/integrate` — a **merge, never a rebase**: rebasing rewrites
   task commits whose exact SHAs were already reviewed. Resolve conflicts
   per the wave rule. Re-run the plan's integration suite on the synced
   HEAD and ledger the sync merge plus its verification. Pre-authorized
   for this plan's integrate branch; pushing stays ask-first. If the host
   has no remote, or the branch is knowingly unpushed, rule and skip.
2. **Whole-branch review** per SDD's **references/final-review.md**, over
   the integrate branch **including the sync merge** (BASE = the recorded
   integrate branch point, HEAD = integrate HEAD), dispatched on
   `reviewer-strong` whatever the task tiers were. Its findings follow
   fix-all like any review's. Seats over ~5 minutes run in the background,
   its pinned model, while the host's cheap checks run.
3. **Land the branch.** Merge `<plan-slug>/integrate` into the host's main
   local branch — a merge, never a rebase; push stays ask-first. Main is
   synced: the remote merged in at step 1.
4. **Finish gate.** After the final fix wave is verified per fix-all and its
   final commit lands, run the host repo's **full gate in the primary
   checkout of the main local branch** at the synced HEAD, ready to push
   once green (`scripts/gate`, timed by the
   [close sequence](../../../docs/process/sprint_workflow_reference.md#close-sequence):
   once per day after the walkthrough; a mid-day landing runs the plan's
   integration suite and affected checks instead).
   Never in any worktree, including integrate: a worktree gate run is not evidence
   (it cannot reproduce the repo's tooling state) and never satisfies the dedupe
   skip, which holds only for a recorded run on this exact HEAD in this checkout.
   The gate may reuse a cached PASS (`scripts/gate_cache.py`); a worktree
   run still never counts. Ledger the command, exit status and output summary.
   Red is findings: fix under fix-all, rerun the failed and affected steps, and
   the full gate only when the fix invalidates the broader result (the
   close-exceptions table).
5. **Final message and cleanup.** Enumerate in the finish message every
   ruling and unfixed review outcome with its tracking ID (P1 backlog
   B-ID in repo work; dated ledger entry elsewhere) and the gate
   evidence. Then cleanup: per task worktree run
   `python scripts/lane_bootstrap.py teardown '.worktrees/<plan-slug>/task-<N>'`
   (removes only the links), remove it (`git worktree remove
   '.worktrees/<plan-slug>/task-<N>'`, then `git worktree prune`).
   A dirty or untracked worktree makes `git worktree remove` fail —
   inspect the residue first, then use `--force` only when it is expected
   scratch. With the final review clean, delete this plan's workspace per
   SDD.

   **Branches are local scratch.** Task, integrate and lane branches
   (including plan-named lane branches) never go to the remote: a plan's
   push authorization covers the host's person branch after the landing
   merge (never main, sprint or day branches; see docs/process/branching.md),
   and a lane branch only when a named consumer is blocked on it
   (push for that handoff, nothing more). Delete each
   branch once the person branch contains its tip (`git branch -d`; then
   `git push <remote> --delete <branch>` if pushed), and the finish
   message lists each branch deleted and any left behind with its reason.
6. Finish per SDD's final-review.md — it hands off to
   `superpowers:finishing-a-development-branch`.
