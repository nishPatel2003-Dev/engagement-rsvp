# Navigation and context

> **Owns:** skill and instruction identity, routing ownership, Tier 0 and loaded-set sizes, entry points, and the `doc_check` checks that keep them in step.
> **Read when:** auditing `AGENTS.md`, a skill, a unit instruction file, or how much context a routed task loads.

## Skills and instructions

Skills and `AGENTS.md` files are current docs; apply the current-doc contract
and these checks to each:

- `doc_check` skill identity: frontmatter name equals the folder, the
  `engagement-rsvp-` prefix on `.agents/skills/`, and a description that
  starts "Use when" with triggers only (no workflow summary).
- Every path, script, flag and command resolves and matches its owner (README,
  `scripts/`, `--help`); one command form per tool across skills.
- Workflow rules, budgets and counts are linked to their owner
  (`docs/process/sprint_workflow.md`, `scripts/doc_tools/budgets.py`), not
  restated; a restated copy that differs is a conflict, an identical one is a
  link candidate.
- No people names (use roles), sprint anecdotes or dated rulings; unit lists
  match `factory.toml` `[[units]]`.
- Renaming a skill: update its frontmatter and incoming links in current docs
  (path-only in active logs; history docs untouched).

## Navigation and context

`AGENTS.md` owns Tier 0 and the task reading matrix; the workflow's Bounded
Context owns sprint-operation rows. Check:

- Tier 0 is stated in one place; other docs point to it.
- One routing owner per operation: a matrix row that duplicates a Bounded
  Context row becomes a pointer to it.
- Mandatory columns link section anchors; whole files belong in the expand
  column. `doc_check` warns per row over its navigation guide; repair by
  anchoring or moving, not by raising the guide.
- Mandatory reads are current docs: a delivered spec or plan routed as live
  becomes an expand item or is replaced by its current owner.
- Every In surface and project skill is reachable from the matrix or Index;
  every row's targets exist; Tier 0 files stay within their budgets and
  section caps.
- `AGENTS.md` is loaded every session: a rule needed only for one task moves
  behind its matrix row when that saves bytes without losing it.
- Measure Tier 0 (`AGENTS.md` plus the active brief's Sprint Goal and today's
  Day Card) and the routed Tier 1 sets; report them against the workflow's
  loaded-set targets (Tier 0 has none: report the total). A Day Card over its
  guide is a finding for the active day only.
- Size warnings on history docs (day files, in-flight specs) are reported,
  not trimmed; `doc_check` legacy counts are closed-sprint info.

## Entry points

The root README owns the human entry: a task-oriented list that links the owner
of each reader task and each top-level `docs/` folder, the root policy docs and
`archive/README.md`. The `entry_points` check fails a missing section or a
missing folder; the fix is a link to the owner, never a new index.
