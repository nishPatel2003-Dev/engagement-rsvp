# Information architecture

> **Owns:** folder purpose and fit, one document type per file, how content splits between assets, the owner-and-summary rule, reader-task routes, the stray-file test, split/merge/move rules, and the drift categories and link rules an inventory walks.
> **Read when:** deciding where a document belongs, whether it should exist, or whether a file must be split, merged or moved.

## Folder purpose and fit

Each current folder has one job; a doc lives where its reader looks for it.

| Folder | Purpose |
|---|---|
| `docs/architecture/` | current structure and contracts |
| `docs/operations/` | how to run and operate |
| `docs/data/` | data reference: registry and its children |
| `docs/process/` | how the team plans and tracks work |
| `docs/vision/` | future direction |
| `docs/sprintNN/` | the active sprint only |
| `docs/superpowers/` | in-flight specs and plans only |
| `archive/` | history: what, when, why; audit trail |

Root policy docs (`README.md`, `AGENTS.md`) stay at the top level; READMEs are short how-to
entry points that link to owners. A new top-level folder needs an Index
bullet, a README entry point and a `doc_files()`/budget rule in the same
change.

## One document type per file

Each current doc is one of: **reference** (facts to consult), **how-to/runbook**
(steps for a task), **explanation/decision** (why the structure is so),
**plan/record of active work** (brief, day files, backlog) or **vision**
(proposals, not commitments). A doc mixing types is split, or its secondary
content moves to the owner of that type. Unit READMEs are how-to entry points
that link owners rather than restate them.

## Content breakdown between assets

`README.md` is the human entry (overview, task-oriented doc map, build/run/
verify). `AGENTS.md` owns agent routing and rules. A skill owns agent
procedure. The owning doc holds the fact. Do not restate an owner's values in
the entry asset; link it. A generated instruction block in an `AGENTS.md`
follows [generated-assets.md](generated-assets.md), never stray-prose removal.

## Owner and summary

One owner per fact. A copy elsewhere is allowed only as a one-line summary
with a link, and never for mutable status, numbers or policy values. Mutable
status (deployment, grants, run state, sprint progress) lives only in its
owner; vision and README link to it. Dated observations stay only if dated and
decision-relevant; otherwise they belong to history.

## Useful summary versus drifting copy

A useful summary names the fact and links the owner; it survives an owner
change. A drifting copy restates the value, so the two disagree as soon as the
owner moves. Replace a restated copy with a link; an identical duplicate is a
link candidate, a differing one is a conflict to reconcile owner-first.

## Reader-task routes

Every reader task reaches its owner through the README entry-point list or the
`AGENTS.md` matrix: understand the system, run locally, deploy or choose an
environment, plan and track work, the current sprint, history. No second
index or tracker; a route added for one task does not duplicate the owner's
table.

## Files with no reason to exist

Empty stubs, duplicated drafts, abandoned plans, obsolete variants, superseded
proposals, and files with no incoming references are candidates. Search
incoming references across the repository before classifying a file as stray:
a compatibility stub, a generated artifact or a local evidence log is not
automatically obsolete. Use git history narrowly when intent cannot be
established from nearby owners and consumers, and propose removal with
evidence; deletion waits for approval outside sprint-close.

## Split, merge and move

- Split or merge along owners and document types, promoting still-live rules to
  their current owner first.
- Preserve anchors that other docs cite: keep the heading, or add `<a id>` in
  the new current file.
- Check every incoming reference before moving; update links in current docs,
  and only link targets in archived and active-sprint records.
- Preview moves with the path tool: `python3 scripts/move_paths.py --map archive/path_map.tsv`. It is a dry run by default and lists the planned `git mv`s and per-file rewrite counts; `--apply` performs them and `--write-index` regenerates `archive/README.md`.
- Never rename an external identifier (resource name, recorded run id) or a
  fixture that mirrors one.

## Drift categories

| Category | Checks |
|---|---|
| References | Relative paths, reference-style links, images, heading anchors, explicit HTML anchors, section numbers, and plain-text file references. |
| File hygiene | Unindexed documents, duplicated drafts, abandoned plans, obsolete variants, empty stubs, and files with no incoming references. |
| Facts | Source names, formulas, filters, thresholds, units, date windows, run identifiers, module ownership, documented commands, API contracts and claims about implemented behavior. |
| Consistency | Current status, accepted versus planned work, decisions, scope, blockers, naming, ownership, contract producer/consumer boundaries, and planned versus implemented states. |
| History | In current docs: delivered/resolved/explored content, dated rulings, names, commit/done-B-ID/closed-sprint pointers (apply the current-doc contract); past observations presented as current facts. |

Resolve links relative to the containing document. Handle URL encoding,
fragments, reference definitions, and renderer-specific heading slugs; do not
mistake fenced examples or external URLs for missing local files. Use an
existing parser/checker when available; manually verify ambiguous scanner
hits. Check duplicate-heading suffixes and explicit anchors before declaring a
fragment broken. For external links, check only relevant accessible targets;
record access limits separately from confirmed broken links. Do not fetch
every external URL.
