# Grooming check table

Linked from the grooming skill Phase 1 (every row must run against the scan and brief evidence).

| Goal | Check |
|---|---|
| Consistent | Status in {Open, Pulled, Deferred, Unresolved}; Pulled ⇔ Pulled into set; Status/Timing/Priority use legend values only (the backlog legend owns Timing; sprint pulls carry the sprint number, not `(pulled)`); story/epic header priority and timing cover their rows; Related holds existing IDs only |
| Brief sync | List Pulled IDs missing from the active brief, and brief IDs whose rows are not Pulled; run `python3 scripts/doc_check.py` for budget and sync checks, once per tree state (rerun only after an edit; parallel seats at one HEAD share one result) |
| Pulled coverage | For every row whose backlog status is `Pulled`, record the brief anchor(s) and whether that anchor covers the current-sprint slice. The coverage denominator is exactly the Pulled-status rows; check core brief IDs separately under Brief sync and never count them as Pulled. Uncovered, mismatched or Daily-File-Map-only IDs are material findings naming the section and a proposed anchor. A mention that only records a pull, candidate or dependency is a mismatch, not coverage; a stretch/cut-first mention counts only when it anchors the current slice with a concrete deliverable, task or outcome. Report `n/m covered`; mismatches do not count. |
| Up to date | For every row, regardless of status, screen current direction, owner docs and relevant implementation evidence; use `git --no-pager log --oneline -S "B-0NN"` for each ID to find history that may establish delivery, a decision, or changed scope. Classify done / slice done / in progress / stale or superseded / duplicate / no evidence. Expand candidate rows and evidence only as needed. History or age alone does not prove an item is done or stale; unresolved claims are evidence gaps. |
| Grouped | The row's outcome serves its story's "I want"; `US-xx:` prefix for E-02 onward |
| Prioritised | Priority and timing still match the vision's [delivery horizons](../../../../docs/vision/vision.md#delivery-horizons), [principles](../../../../docs/vision/vision.md#product-principles) and [yardstick](../../../../docs/vision/vision.md#yardstick), the active brief's Sprint Goal plus Intent/Out of scope, and direction decisions in the log |
| Concise | Cells hold current outcome, anchors and done criterion only. Flag narratives, results, code walkthroughs, repeated text, historical dates, names/attributions, meeting or ruling notes, and commit hashes. Never embed a figure a tool computes (byte sizes, row or box counts, line numbers); name the owning command or symbol instead. Keep a date only when it defines a current fact, deadline or acceptance condition; keep a name only as contact for an open action. Move resolved rationale/history to git or the sprint log under AGENTS.md; align current-doc cleanup with the [doc-drift current-doc contract](../../engagement-rsvp-doc-drift/references/archive-and-history.md#current-doc-contract). |
| No strays | Follow-ups, spillovers, deferrals and TODOs in the brief, log, day plans and code with no B-ID; B-IDs cited anywhere but absent from the backlog and not logged as merged/deleted. For each proposed deletion/merge, search backlog Item and Related cells, current docs and the active brief, and relevant source/tests for the old ID. Classify live references versus historical attribution; propose removing or repointing live references and name every affected file, including tests that assert on the backlog. Preserve sprint logs, closed-sprint artifacts and `docs/superpowers/` as history; do not alter production behavior just to erase a historical ID. |
| No redundancy / resolved work | Overlap pairs (backlog-items step 2 classes); "no action" rows; rows superseded by a decision or already addressed. For answered/explored work, identify the owning doc; if a result remains current but is not recorded there, propose that doc edit alongside the backlog change. Keep historical rationale in git or the sprint log, and delete the row if no actionable work remains. Propose a separate B-ID for a real follow-up; never keep a resolved row merely as provenance. |

## Handoff and unattended runs

- **Apply handoff:** before dispatching selected findings, recheck at HEAD every line number, measured figure and code claim they carry, or swap it for a stable anchor (symbol, heading). Report any corrected value as a deviation from the proposal.
- **Unattended run** (grooming requested, user absent): apply only mechanical findings; queue every material finding, deletions included, as the Phase 2 proposal for the user's ruling. A standing instruction to commit findings is not a ruling on any material finding.

## Deletion sweep and apply verification

- Deletion/merge findings include an ID sweep of backlog Item/Related, current
  docs, active brief and relevant source/tests. Name affected files and
  propose each removal/repoint; preserve logs, closed-sprint artifacts and
  `docs/superpowers/` as history.
- Apply verification: `git --no-pager diff --check`; no `?` or `�` where `—`,
  `→`, `≤` or `·` belong; Status/Pulled into/Timing sync re-checked; after brief
  edits, pulled coverage recomputed (each pulled ID anchored in a
  scope-bearing section, no brief-only IDs); run `python3 scripts/doc_check.py`.

## Pulled set and coverage

- Pulled set: only backlog rows with status `Pulled`; core brief rows are
  checked separately for brief/status sync, not added to the Pulled count or
  coverage denominator. A Pulled into naming another sprint is a finding.
- Coverage: a pulled ID is covered only when a scope-bearing brief section
  (Deliverables `Backlog` column, Sprint Design/scope, Day Goal Map,
  decision/quick-close row) anchors the item's current-sprint slice. A
  mention only in Daily File Map, Out of scope, deferred sub-scope or
  history does not count.
