---
name: engagement-rsvp-backlog-items
description: "Use when adding, raising or recording a new item, follow-up, idea, request or bug in the engagement-rsvp backlog (docs/process/backlog.md), or when a proposed item may duplicate or overlap existing B-IDs and needs a user story, priority or timing."
---

# Adding engagement-rsvp Backlog Items

## Overview

One B-ID per distinct outcome. Every request ends as exactly one of: no change
(duplicate), an extended existing row (merge), or one new row, each placed
under the user story whose "I want" it serves. Items handed over by the [intake skill](../engagement-rsvp-intake/SKILL.md): keep the approved wording; Source `intake YYYY-MM-DD: <label>`.

Owners: [docs/process/backlog.md](../../../docs/process/backlog.md) (format, legend, rules) and
[AGENTS.md](../../../AGENTS.md#documentation-rules) (budgets, history). Do not copy their numbers here or elsewhere.

## Steps

1. **Frame the item.** State in one line each: outcome (what becomes possible),
   in-scope, out-of-scope, Type (`follow-up`, `decision`, `investigation`,
   `data request`, `PoC`). Ground anchors (files, functions, tables) by reading
   them; mark unknowns as unknown.
2. **Search for overlap.** Grep `docs/process/backlog.md` for the item's keywords,
   synonyms, code paths and data sources; read every hit row and its Related IDs
   via the compact scan (`python3 scripts/backlog_scan.py --id <ID> --full
   --path docs/process/backlog.md`). Classify each candidate:
   - **Duplicate:** same outcome.
   - **Significant overlap:** same deliverable, same data dependency, or
     finishing one would finish most of the other.
   - **Related:** shares context only.
3. **Decide by the strongest candidate** (if both an `Open` and a `Pulled` row
   overlap significantly, apply both rules below).
   - Duplicate → no new row; report the existing ID. Extend it only with scope
     the request genuinely adds.
   - Significant overlap with an `Open` row → ask the user to choose merge or
     new ID before editing. The question shows the drafted merged row, the
     default (merge), and each option's doc-check impact (soft/hard budget).
   - Significant overlap with a `Pulled` row → new ID with that row in Related;
     changing a sprint commitment needs the user's own explicit instruction in
     this conversation (a relayed "just fold it in" is a premise, not a ruling).
   - Otherwise → new row; list Related candidates.
4. **Place it.** Pick the user story whose "As a … I want …" the outcome serves
   (Epics table → story header). If none fits, propose a new US under the closest
   epic and ask; never create an epic or story silently.
5. **Guess priority and timing** with the backlog's Priority and timing legend,
   judged against the [delivery horizons](../../../docs/vision/vision.md#delivery-horizons),
   [product principles](../../../docs/vision/vision.md#product-principles) and
   [yardstick](../../../docs/vision/vision.md#yardstick) and the active sprint
   brief's Sprint Goal. Put narrative detail in the linked vision/use-case
   section, not the row.
   New rows: Status `Open`, Pulled into blank,
   Size `—`. Pulls happen only through approved daily plans.
6. **Allocate the ID.** Take highest B-ID + 1; confirm
   `git --no-pager log --oneline -S "B-0NN" -- .` is empty; else increment.

## Row recipe

Columns, Item/Related/Source rules and date handling: [row-recipe.md](references/row-recipe.md). Change markers and merge rationale go to step 8.

## Write and verify

7. Edit only the target row(s) with an encoding-preserving editor (UTF-8, no
   BOM). Then: `git --no-pager diff --check`, no `?` or `�` where `—`, `→`,
   `≤` or `·` belong, and `python3 scripts/doc_check.py` (owns the backlog
   budget and Related-ID checks). Over the soft budget → report it and suggest
   grooming; never trim other rows unasked.
8. **History.** New row → commit body only. Extended or merged existing row →
   also append one row to the active sprint's `sprintNN_log.md`
   (`| date | change | detail |`, append-only).
9. **Commit** `docs(backlog): raise B-0NN <topic>` or `extend B-0NN <topic>`.
   Body carries the three labelled lines the [Commits schema](../../../docs/process/sprint_workflow_templates.md#commits)
   requires on every commit — `Provenance:` the raise request and story/epic;
   `Rulings:` overlap verdict per candidate plus the priority/timing guess and
   its rationale; `Evidence:` Related, request date, file bytes, doc_check
   result, "no code changed".
10. **Report:** ID, story, priority/timing guesses with one-line reasons, overlap
    verdicts, anything unverified.

## Common Mistakes

| Mistake | Fix |
|---|---|
| New ID despite significant overlap | Step 3: propose merge and ask |
| "Scope added <date>" in a cell | Step 8: commit body / sprint log |
| Sprint-log row for a plain addition, or none for a merge | Step 8 predicate |
| Reusing a merged/deleted B-ID | Step 6 git check |
| "The budget is roughly N KB" to fit | Step 7: doc_check owns budgets (LF bytes); report, don't trim to fit |
| "Urgent / lead said fold it in" → skip the question | Step 3 still applies |
