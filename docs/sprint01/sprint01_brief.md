# Sprint 01 brief — Guest envelope and RSVP, locally

> **Owns:** the Sprint 01 brief — scope, goal, capacity, candidate order and current blockers.
> **Read when:** executing Sprint 01 or planning its days.
> **Status:** Active — Approved 2026-12-27; Brief R1.
> **Workflow:** [Shared sprint workflow](../../docs/process/sprint_workflow.md).

## Sprint Goal

Sprint goal: on a local setup, a synthetic household opens the envelope on a phone-sized screen, in English or Gujarati, and submits and updates its RSVP; wrong details are refused and repeated failures lock out.
Journey: advances [H1 — First live version](../../docs/vision/vision.md#delivery-horizons) (guest side, locally). Left for later: admin site (dashboard, CSV, invites), scroll-story sections, stop-motion entrance and real assets, creating staging/production Supabase projects (approval each) and deployment.
Done when:
- `scripts/gate` is GREEN with the `web` unit test and lint steps and the database tests; the EN/GU key-parity test passes; the design lint rejects a raw colour (Nishal verifies from gate output).
- A Playwright walkthrough at 360×740 in both languages covers: correct login, wrong surname refused with a neutral message, lockout after 5 failures, RSVP submit (Whole family + headcount, and a fixed size), thank-you and Update RSVP (Nishal reviews the walkthrough evidence).
- Close evidence recorded: walkthrough, `doc_check` pass and the actual day-close gate verdict; skipped legs never count as green.
Dependencies: see the Day Goal Map.
Current blockers: none for local work; photos, doodles and the reference video are not needed (placeholders).

## Sprint Team

Capacity owner ([Standing Rule 1](../../docs/process/sprint_workflow.md#standing-rules)).

| Contributor | GitHub | Role | Day 1 | Day 2 | Day 3 | Day 4 | Day 5 |
|---|---|---|---|---|---|---|---|
| Nishal Patel | nishPatel2003-Dev | lead | 6 | 6 | 6 | 6 | 6 |

## Sprint Design

Capacity: Nishal, 5 days × 6 h = 30 h (Sun 27 Dec - Thu 31 Dec); sole lead, approver and developer; agents implement.
Constraints: local only — no cloud writes, Supabase project creation or deploys without per-action approval ([DATA_SAFETY](../../DATA_SAFETY.md), [environments](../../docs/operations/environments.md)); synthetic data only; design rules in [design-system](../../docs/architecture/design-system.md); boundaries in [architecture](../../docs/architecture/architecture.md#boundaries-and-dependencies).
Design revision: R1; approval evidence: [sprint log](sprint01_log.md#entries), 2026-12-27 approval entry.

Proposed candidates, not pulls (order by value for the sprint goal):

| # | Candidate | B-IDs | Why now |
|---|---|---|---|
| 1 | Scaffold, `web` unit and gate steps | B-001 | Everything else builds on it |
| 2 | i18n keys, toggle, parity test | B-003 | Bilingual from the first screen |
| 3 | Local Supabase schema, RLS, seed, pgTAP | B-002 | Login and RSVP need it (local part only) |
| 4 | Envelope gate and `guest_login` with lockout | B-004 | Core of the sprint goal |
| 5 | Design tokens, fonts, base components, design lint | B-011, B-012 | Done-when design lint; Gujarati fonts |
| 6 | RSVP card with update and deadline lock | B-007 | Completes the guest flow |
| 7 | Stale approval list in environments.md | B-023 | Small doc fix |

In-flight specs and plans for this sprint live under [docs/superpowers](../../docs/superpowers/README.md).

Pulled B-IDs: B-001, B-003 (Day 01 plan r1; both done Day 01); B-002 local slice (Day 02 plan r1; cloud slice stays in B-002).
Carried to a later sprint: B-005, B-006, B-008, B-009, B-010, B-024 (admin and story sections); asset and wording items B-013 to B-017.

## Day Goal Map

| Day | Outcome Goal | Dependencies / Constraints |
|---|---|---|
| 1 | App skeleton builds and its tests run in the gate; EN/GU placeholder content with toggle and key-parity test (Nishal, 6 h) | toml r3 (`web` unit, gate steps) needs approval |
| 2 | Local database with approved tables, RLS and synthetic seed; database tests pass (Nishal, 6 h) | Docker default; staging fallback needs approval; local only |
| 3 | Login end to end: phone + surname, lockout, neutral errors, behind a basic envelope screen (Nishal, 6 h) | Day 2 |
| 4 | Design foundation: tokens, self-hosted fonts rendering Gujarati, paper/Polaroid/button pieces, design lint (Nishal, 6 h) | Day 1; envelope restyled with them |
| 5 | RSVP card (party size, submit, thank-you, Update RSVP, deadline lock), phone walkthrough in both languages, day close (Nishal, 6 h) | Days 3 and 4 |

## Daily File Map

Planning index, not a code inventory. One row per day as its design and plan are created
under `docs/sprint01/days/`.

| Day | Design | Plan | Outcome / notes |
|---|---|---|---|
| 01 | [design](days/day01_design.md) | [plan](days/day01_plan.md) | Closed 2026-12-27; goal met, gate GREEN; outcome in the [sprint log](sprint01_log.md#entries) |

Daily files follow the [Day Card skeleton](days/README.md).

## Stakeholder input log

| Received | Input | Disposition |
|---|---|---|
