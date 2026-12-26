---
name: engagement-rsvp-doc-drift
description: "Use when auditing, tidying or repairing engagement-rsvp documentation or agent guidance (architecture, operations, AGENTS.md, project skills, READMEs, tests), or running the ad hoc repair or sprint-close documentation pass: broken links, stale or conflicting facts, ownership/contract/command drift, suspect stray files, routing or context bloat, a new unit or doc type, or history in current docs (delivered work, resolved questions, dated rulings, people names). Backlog-specific audits go to engagement-rsvp-backlog-grooming."
---

# engagement-rsvp Documentation Drift

## Outcome

Restore lean, navigable docs: one current owner per fact, stating only what is
true or intended now, reachable through bounded routing; history lives in
`archive/` beside a working index. Git commits carry what changed and why.
Shared by Copilot and OpenCode; use equivalent tools.

Default to the repository root. Current structure has one owner,
`docs/architecture/architecture.md`; when structure facts sit elsewhere, the
skill proposes the move to the owner. READMEs, `AGENTS.md` files, skills,
package scripts, workflows, source and tests are evidence. Outside the
project inspect only dependencies and incoming links; ask before editing
another project. Commands come from the applicable README or package scripts.

## Modes

| Mode | Edits | Files | Use |
|---|---|---|---|
| Audit-only | none | none; answer in chat | a drift question, a pre-planning check |
| Ad hoc repair | repairs current docs in place | no new audit docs | a reported drift, a new unit or doc type |
| Sprint-close | applies the archive move for the closing sprint | updates the archive index | the documented close run |
| Legacy migration | one baselined file: a doc gets Owns/Read when, facts moved to owner docs, link or archive; code gets history-style comments rewritten (dates, sprint refs to git history) or a reasoned `prose_allowlist.txt` entry for legitimate domain wording (a schedule day, an algorithm step) | deletes its `scripts/doc_tools/legacy_baseline.txt` line in the same commit | shrinking the legacy count |

State the mode at the start. Ad hoc repair moves or deletes a file only with
explicit user approval; sprint-close may apply the planned archive move. The
default is ad hoc repair. Never add baseline lines except via
`factory legacy scan --write` with user approval; a doc created after install
is fixed, not baselined.

## Phase order

1. **Contract** — read root `AGENTS.md`; follow its routing, documentation,
   history and validation rules. Inspect status read-only; preserve user
   changes and untracked work. Find the active sprint by the project rule; read
   its brief and only relevant owners. Load the current-doc contract from
   [archive-and-history.md](references/archive-and-history.md).
2. **Surfaces** — build the In/Out surface table with a reason per row;
   [surfaces.md](references/surfaces.md).
3. **Inventory** — walk In rows in bounded groups, owner first, against the
   drift categories and link rules in
   [information-architecture.md](references/information-architecture.md).
4. **Reconcile** — evidence per finding, owner-first;
   [facts-and-ownership.md](references/facts-and-ownership.md).
5. **Current-doc contract** — rewrite every line that is not a present-tense
   fact, live direction, open question or vision step; the table and keep
   rules are in [archive-and-history.md](references/archive-and-history.md).
6. **Repair** — owners before references, link chains, indexes, moves;
   [facts-and-ownership.md](references/facts-and-ownership.md) and the
   split/merge/move rules in
   [information-architecture.md](references/information-architecture.md). Before
   dispatching a repair, recheck at HEAD every line number, measured figure and
   code claim it carries, or swap it for a stable anchor (symbol, heading).
7. **Validate** — checks and close criteria in
   [facts-and-ownership.md](references/facts-and-ownership.md).

Run `python3 scripts/doc_check.py` once per tree state: at the start and after each repair group,
never again on an unchanged tree; parallel seats at one HEAD share one result.
Reconcile FAIL/WARN/INFO, checking ambiguous hits. An unfilled bootstrap marker inside a
factory slot is INFO while the doc is unbootstrapped, not drift.

## Scope by surface

| Surface in scope | Reference |
|---|---|
| Agent routing, skills, Tier 0 and loaded-set sizes | [navigation-and-context.md](references/navigation-and-context.md) |
| Application structure, contracts, sprint and day artifacts | [contracts.md](references/contracts.md) |
| Generated sections and vision pages | [generated-assets.md](references/generated-assets.md) |
| Closing a sprint | [sprint-close.md](references/sprint-close.md#sprint-close-mode) |
| Data registry and its child docs | [data-corpus.md](references/data-corpus.md) |

Backlog-specific audits go to the `engagement-rsvp-backlog-grooming`
skill; this skill covers the surrounding docs. Hand backlog findings to
grooming, one line each: this skill raises no B-IDs, and backlog lookups use
`scripts/backlog_scan.py`, never pages of `backlog.md`.

## Report contract

Every run reports per [report-contract.md](references/report-contract.md); skips are never passes.

## Example requests

- "Audit only: we added a new unit; what drifted?"
- "Are sessions loading too much? Audit routing and context bloat."
- "Close the sprint's documentation: run the doc-drift sprint-close pass."
