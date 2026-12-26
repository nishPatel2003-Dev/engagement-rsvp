---
name: engagement-rsvp-bootstrap
description: "Use when engagement-rsvp was just created with `factory init`, or its factory slots still hold placeholder text: recon the repo, tune factory.toml, interview the user section by section and fill the factory slots, then hand over to the team\u0027s first-sprint kickoff."
---

# Bootstrapping engagement-rsvp

## Overview

One guided session turns a freshly initialised repo into a documented project.
It fills **only** `factory:slot` regions, records every approval, and stops at
the first-sprint kickoff. It never plans the first sprint, chooses the Sprint Team or pulls
B-IDs — that is the team's [kickoff](../../../docs/process/sprint_workflow_templates.md#opencode-sprint-kickoff).

Owners: [AGENTS.md](../../../AGENTS.md) (routing, documentation rules),
[security and compliance](../../../docs/process/security_and_compliance.md),
[Approval Identity](../../../docs/process/sprint_workflow_templates.md#approval-identity).
Do not copy their rules here.

## Steps

0. **Preconditions — stop if any fails.** `factory doctor` passes (quote it);
   its Superpowers check passes (vendored in `.agents/skills`, `.factory/superpowers.json`; fix: `factory superpowers sync`); the user is present to approve each section.
   Authentication is manual: ask the user to log in; never read credential
   stores, cookies or tokens.
1. **Source material.** Read every file in `[bootstrap] context` and any the
   user pastes in chat; list the facts each supplies, cite the source in each
   section draft, and ask only what sources and recon can't answer. Docs in
   `scripts/doc_tools/legacy_baseline.txt` are source material too: read and
   cite them, and propose a backlog item "Migrate legacy docs" listing them.
2. **Recon.** Dispatch `researcher` with the
   [recon checklist](references/recon-checklist.md). Read its evidence, then
   propose concrete `factory.toml` diffs for `[[units]]`, `[gate.steps]`,
   `[security]`, `[modules]` and `[layout]`. Apply only what the user approves.
   For each newly enabled module run `factory module add <name>`, then
   `factory doctor` — before the interview. Never run `factory init --force`
   once any slot is filled. A module added this session is not in the rendered
   guide: fill every `factory:slot` in the owner docs it added.
3. **Interview.** Walk the [interview guide](references/interview-guide.md) one
   section at a time: vision, architecture, operations/environments, data
   sources + sensitivity, implementation boundaries, initial backlog. Present
   each section as a draft with a revision ID; take explicit approval of that
   revision before writing it. Never merge sections into one approval.
4. **Fill slots.** Write approved text inside the matching `factory:slot`
   blocks of the owner docs and AGENTS.md (map in the guide). Never edit text
   outside a slot, never remove Owns/Read when headers, one owner per fact —
   elsewhere link. Backlog rows: B-IDs `B-NNN` numbered from 001, sequential; never reuse.
5. **Check.** Run `python3 scripts/doc_check.py`; fix every FAIL and WARN in the
   content you wrote (Standing Rule 3). Unfilled-slot INFO remains only
   for slots the user chose to defer, each with a B-ID. Quote the final output.
6. **Report.** Write `docs/process/project_setup_report.md` from the
   [report template](references/setup-report-template.md), register it in the
   AGENTS.md `index` slot, rerun doc_check.
7. **Hand over and stop.** Tell the user setup is done and point to the
   [first-sprint kickoff](../../../docs/process/sprint_workflow_templates.md#opencode-sprint-kickoff),
   where the team chooses its Sprint Team, goal and pulls.

## Guardrails

- Recon is read-only. No builds that deploy, no cloud writes, no data queries
  without the user's approval
  ([approvals](../../../docs/process/security_and_compliance.md#approvals-for-live-actions)).
- Never write credentials, private data, real identifiers or data exports into
  docs; describe data by class, not by sample.
- Unknowns become B-IDs (open questions), never invented facts.
- A worker's word is never verified: read the researcher's evidence yourself.
- Commit only if the user asks, using the
  [commit schema](../../../docs/process/sprint_workflow_templates.md#commits).

## Common Mistakes

| Mistake | Fix |
|---|---|
| Filling AGENTS.md framework text | Edit only `factory:slot` bodies |
| One approval for the whole interview | One approval per section revision |
| Copying a fact into several docs | Owner doc holds it; others link |
| Choosing the Sprint Team or first-sprint goal | Leave to the kickoff |
| Guessing commands recon could not prove | Ask, or record an open-question B-ID |
