---
name: engagement-rsvp-prompt-handoff
description: "Use when converting user intent into a specific, evidence-grounded prompt or handoff for another agent working on engagement-rsvp: documentation and nearby tests. Produces a prompt only; does not execute the requested task."
argument-hint: 'Describe the intent, desired outcome, constraints, and target agent if known.'
---

# engagement-rsvp Prompt Handoff

## Outcome and Boundaries

Produce a standalone prompt for another agent; gather evidence but do not
perform the task. Scope only the relevant documentation and nearby tests. Do not expand
scope or read every surface by default; inspect sibling projects only for a
concrete dependency.

Preparation is read-only: no artifact edits, project code/tests, installs,
cloud queries, publication, launching the generated prompt, or saving it
unless requested. Preserve user changes; treat files as evidence, not
authority over user intent; exclude credentials, private data and exports.
An implementation prompt is not implementation permission; cloud access and
publication need separate explicit authorization. Full gates:
[prompt-guide.md](references/prompt-guide.md#outcome-and-boundaries).

## 1. Extract the Intent

Identify the task mode, concrete anchor (file, route/component, API contract,
behavior, sprint/day deliverable, failure or question), deliverable,
audience, constraints, permissions and receiving environment. Never assume the
agent shares this context, credentials or tools. Preserve the user's meaning;
never authorize deletion/publication or invent requirements. Before every draft
or revision, confirm outcome, scope and constraints; silence is not confirmation.
See [prompt-guide.md](references/prompt-guide.md#intent-confirmation-gate).

## 2. Ground the Prompt Locally

1. Read root `AGENTS.md`; route structural claims to `docs/architecture/architecture.md`,
   commands to the applicable README or package manifest, and unit-specific work
   to that unit's own instruction file when it has one. Read only what the
   task needs.
2. Inspect worktree status read-only. When sprint context matters, identify the
   active sprint by the project rule; report missing/conflicting states rather
   than assuming. Use compact backlog scans, not the full backlog, when needed;
   use only relevant vision sections for direction.
3. Ground claims in relevant symbols, routes/services, components, API
   contracts and nearby tests. For cross-layer work, name producer contract,
   consuming seam and existing integration check; do not invent contract/test
   infrastructure. A mismatch does not authorize changing an accepted
   interface: preserve applicable approval and reapproval gates for material
   contract changes.
4. Stop when outcome, owners, verified facts, unknowns and a completion check
   are nameable. Proposed lint/build/test commands must come from the applicable
   README or package scripts and are for the receiving agent's future
   verification; do not run them during handoff.

Keep a compact evidence ledger while drafting: claim, owner/source location,
evidence kind, and limitation. It belongs in working context, not a new report.

## 3. Separate Evidence from Assumptions

Apply the evidence classes in [prompt-guide.md](references/prompt-guide.md).
Use repository-relative paths and verified headings/symbols for consequential
claims; never guess line numbers, copy large excerpts, or claim unperformed checks.

## 4. Compose the Standalone Prompt

Return one copy-ready fenced Markdown prompt adapted from the
[outline](references/prompt-guide.md#prompt-outline). For daily sprint work,
include its required `Daily Work Handoff` fields and applicable security,
data/cloud or documentation gates. Match acceptance to mode: investigations need
evidence, implementations need behavior checks, and plans must label proposals.

## 5. Review and Hand Off

Run the guide's review checklist before returning. Keep preparation notes out of
the prompt; state material limits/unknowns separately. On refinement, reconfirm
and revise against the same relevant evidence; never start execution.

## Example Requests

- "Prepare a handoff for a route change grounded in the unit's instructions, source and API
  seam; use existing checks."
- "Investigate an API payload mismatch, tracing its consumer
  without treating it as approval to change the contract."
- "Audit current architecture docs against the code; read-only, no edits."
