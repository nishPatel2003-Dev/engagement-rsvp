# Facts and ownership

> **Owns:** evidence rules, owner-first repair, registered policy values and mutable status, conflict markers, minimal-repair discipline, and the validation and close criteria.
> **Read when:** reconciling a finding, choosing a repair, registering a new owned value, or validating and reporting a run.

## Evidence rules

- Current intent comes from explicit user direction and the applicable owning
  decisions/specifications. Implementation claims require inspecting the actual
  code and nearby tests; a plan or passing test alone is not proof of
  delivered behavior. Surface discrepancies rather than changing intent to match
  code or changing code to match prose.
- Empirical numbers require run evidence (evidence log or commit) to verify;
  the doc keeps the number and what it measures, not the run date or job id.
  Stored outputs are snapshots and may be stale, not current ground truth. Do
  not recompute cloud facts during a cleanup without explicit permission.
- Recency alone does not establish authority. Distinguish a superseded decision,
  an implementation gap, and an incorrect description before choosing a repair.
- Record each finding in working context only: location, conflict, owner,
  evidence, proposed repair and confidence. Before a repair group, name a
  falsifiable drift hypothesis and the smallest disproof check.
- Cloud work needs explicit permission and the applicable
  [security gates](../../../../docs/process/security_and_compliance.md); never
  publish as cleanup.

## Owner-first repair

Fix the fact owner first, then replace conflicting copies with concise links
where appropriate. Keep status documents focused on current state, not a
transcript of prior states. Do not introduce fresh duplicate numbers. Repair
the complete reference chain for moved or renamed content, and preserve
intentional compatibility stubs and stable section anchors used by code
or tests. Avoid heading renumbering or large reorganizations for cosmetic gain.

## Mutable status and policy numbers

`doc_check` enforces two registries in `scripts/doc_tools/policy.py`:

- `POLICY_VALUES` — a value owned by a policy doc (a byte cap, a budget, a time
  window) with its owner path, topic pattern, value pattern and expected value.
- `STATUS_TOPICS` — a status phrase (deployment, grants, run state) with its
  owner path and pattern.

The checks are `policy_numbers` and `mutable_status`. A value or status topic
may appear outside its owner only in a line that links the owner. **Every new
owned value or status topic is registered in the same change** that introduces
it; an unregistered owned value found during a run is reported, never left
silent. Owner paths are literal strings, so a doc move updates its registry
entry in the same change.

## Conflict markers

When the evidence is insufficient or contradictory, keep the disputed content
in place and mark it `CONFLICT Cn` rather than guessing an owner. Resolve it
with a dated entry in the owning sprint log, then remove the marker. Surface
every open marker in the report. Never manufacture a replacement fact or
silently choose the most convenient copy.

## Minimal repairs

1. Fix the owner first, then link copies. Repair the whole reference chain for
   moved or renamed content.
2. Update the relevant index when keeping a genuinely useful unindexed
   document. Propose deletion, archival or consolidation of suspected stray
   files with evidence and incoming-reference checks; ask for approval before
   deleting or moving them unless the run is sprint-close and the move is in
   the plan.
3. Leave history docs (sprint logs, closed-sprint dirs, in-flight spec files
   no routing row or Open/Pulled backlog item names as live) untouched;
   never rewrite old outcomes there. In current docs prune per the current-doc
   contract: git is the record, so add no supersession links, log pointers or
   log entries for the pruning; the commit body says what was removed and why.
4. Respect size budgets and existing style. Avoid mass reformatting, unrelated
   prose polishing, new audit markdown, or changes to agent instructions merely
   to bypass an existing rule. Sprint-log entries record decisions and
   outcomes per project guidance, not documentation cleanup.

## Validation and close

Immediately after the first substantive repair, run the smallest relevant check
before making more changes. For a link repair, resolve the target and anchor;
for a factual correction, compare against the cited owner/evidence. Repeat
after each adjacent repair group, then validate the completed scope.

- Run `python3 scripts/doc_check.py`.
- Grep touched current docs for these history markers; each survivor must meet
  a keep rule in the current-doc contract.

```text
20\d\d-\d\d-\d\d
Ruling\s*\(
\blanded\b
\bAnswered\b
\bB-\d+\b
```

- Recheck touched links and incoming references.
- Reconcile repaired facts across their owner and consumers; distinguish
  resolved drift from unresolved implementation gaps and access-blocked
  empirical claims.
- Check changed documentation against size/ownership rules and inspect the
  final diff for unrelated edits, accidental deletions, and private content.
- Never count skipped checks as passes or claim a clean corpus when only a
  subset was checked.

Finish with a concise account of scope inspected, repairs made, checks
performed and their result, allowlist entry counts per file, unregistered
owned values found, unresolved conflicts, deletion candidates awaiting
approval, and anything not verified. Include file references.
