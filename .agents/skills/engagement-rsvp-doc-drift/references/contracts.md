# Contracts

> **Owns:** the application-structure and contract checks, and the sprint and day artifact approval rules an audit applies.
> **Read when:** the architecture owner, an API or integration seam, a unit README, or a sprint or day artifact is in scope.

## Sprint and daily artifact checks

For sprint and day workflow artifacts, read Bounded Context and the relevant
section of the shared workflow (`docs/process/sprint_workflow.md`). Do not
expand a daily audit into a corpus-wide scan or load past days and sprints
without a concrete dependency or history question. Days, not new phase
documents, own planning. Include these required fields in findings: owner,
daily goal reference, B-ID or slice, design/plan revision, approval evidence,
dependency and handoff state, and confidence (use Not applicable where
appropriate). Compare the brief's current goal map with daily designs, and
plans with their owning design; do not mistake proposed scope for accepted
work.

Verify approval against the actual user decision and exact document/revision.
Material edits require a new revision; never accept a reused revision as
unchanged approval. Hashes are optional: their absence alone is not missing
authorization. A generated Approved field, scope-only confirmation or another
revision's decision is not approval. Distinguish ordinary progress updates from
material contract changes requiring reapproval. Check partial item completion,
carryover choices and integration claims against their evidence; do not infer
successful integration from a proposed interface.

Repair references or unsupported status only within authorized scope. Flag
missing decisions and present choices; do not approve work, change goals or
acceptance or contributor allocation, roll work over, close partial parent items
or rewrite historical plans as accepted. Audit-only mode remains read-only.

## Application structure and contract checks

- Use `docs/architecture/architecture.md` as the current structure owner.
  Consult the root README, each relevant unit's README or `AGENTS.md`
  (surface-table rows) and package manifests only as relevant to the audit.
  Exact startup, build, test and CLI subcommand lists come from the applicable
  unit README or package scripts, not an inferred or stale copy in another
  document; one command form per tool across READMEs.
- Check module ownership across every surface-table unit against the
  architecture owner. For API or integration changes, trace producer routes
  and contracts to the consuming seam and the relevant integration evidence.
  Distinguish an implemented route or component from a planned or placeholder
  state; a plan alone does not establish delivery. A documented mismatch is not
  approval to change an accepted interface; require the applicable user or
  design approval and reapproval for material contract changes.
- A generated instruction block in an `AGENTS.md` follows the
  generated-versus-authored rule in [generated-assets.md](generated-assets.md).
  Before proposing any removal, check the current owner and incoming
  references; deletion or moves still require explicit approval outside
  sprint-close.
