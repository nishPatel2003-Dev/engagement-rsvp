# Archive and history

> **Owns:** the current-doc contract, archive placement and index, path-map kinds, link-target-only rewrites, sprint and day reference cleanup, and the history allowlist.
> **Read when:** deciding whether a line is current or history, archiving or moving a file, or cleaning a sprint or day reference out of current state.

## Current-doc contract

Current docs are every doc except history: logs, day designs/plans,
closed-sprint dirs and in-flight spec files that no routing row or
Open/Pulled backlog item names as live. Leave history untouched.

Each current-doc line is one of: a fact true now, a live direction or idea, an
open question/blocker, a rejected option (what and why, no date or name), or a
vision journey step. Write it present tense with its owner link. Rewrite every
other line:

| Line holds | Becomes |
|---|---|
| Delivered/answered/resolved item | the resulting fact ("runs as X"), or nothing if owned elsewhere |
| Done steps, superseded proposal, explored-then-dropped option | deleted; a rejected-options line if agents would re-propose it |
| Date | kept only if part of the fact (data as-of, expiry, deadline, scheduled event) |
| Person or a dated ruling with a name | the rule itself; a role or name only as contact for an open action |
| Commit hash, done B-ID, closed-sprint brief/day/task/revision id, log pointer | deleted (git has it); keep Open/Pulled B-IDs (`scripts/backlog_scan.py --id`) |
| Measured number | the number and what it measures, if it drives a current decision |

Vision journey steps follow the rules in
[generated-assets.md](generated-assets.md). Pruned content goes only to the
commit body (what was removed and why): no log entry, history section or
supersession note. Keep old anchors that history docs cite as `<a id>`.

## Archive placement and index

History lives in a top-level `archive/` outside `docs/`, so current-doc
searches and budgets never touch it. `archive/README.md` opens with the fixed
banner `Historical record — not current guidance; current facts live in [docs/](../docs/).`,
then an index table (archived path, original path, sprint, title) generated
between the index markers, then the old-to-new path map. Archived files carry
no banner; location marks them. A root `.ignore` lists `archive/` so default ripgrep
searches skip it, and only the history-question route in `AGENTS.md` sends a
reader there.

## Path map kinds

`archive/path_map.tsv` is a tab-separated table with header `old\tnew\tkind`:

- `move` — `git mv` the file; `git log --follow` keeps its history.
- `legacy` — the old path no longer exists; rewrite references to `new` only.
- `removed` — `new` is `-`; the target was deleted earlier and the map records
  its absence so an unresolved archived link is not a defect.

A trailing slash marks a directory prefix entry. Never map an external
identifier or a fixture that mirrors one; those are allowlisted, not renamed.

## Link-target-only rewrites

An archived file changes only its link targets so links resolve from the new
location; no other text changes. Do not rewrite fenced or plain-text paths
inside archived files, and never rewrite outcomes. In active-sprint records
only link targets change. Verify with a word diff against the pre-move blob.

## Sprint and day reference cleanup

No current file name or content names a closed sprint or day. A still-used
script or module gets a purpose name; a one-off that is done, with evidence,
is archived or deleted: (done code is deleted instead — git history holds it, cited in the closing commit; provenance-worthy artifacts move under `archive/` beside their sprint, `designs/` for specs and plans). Content
becomes the rule it stands for, or an archive link where provenance matters.
Allowed: the active sprint dir, in-flight specs, `archive/`, the backlog Timing
and Pulled-into columns, and external identifiers (resource names, recorded
run ids and their fixtures) allowlisted by exact token; the
surrounding prose still loses any sprint narrative. The `sprint_refs` and
`prose` checks enforce this.

## History allowlist and reasons

`scripts/doc_tools/history_allowlist.txt` holds one entry per line as
`relpath<TAB>regex<TAB>reason`; blank lines and `#` comments are ignored. A
kept date or name needs an entry with a reason (data as-of, deadline, contact
for an open action). An entry without a reason, or one that matches nothing,
warns. Report entry counts per allowlist file on every run.
