# Day 02 — Local Supabase schema, security and seed Implementation Plan

> Owns: Day 02 task assignment, dependencies and execution progress.
> Read when: executing or checking Day 02 tasks.
> Status: Approved; revision r2 (adds T3 for design r2); approval evidence: [sprint log](../sprint01_log.md#entries), day 02 plan r2 entry.
> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.
> **Review findings:** fix every finding, Minor included, before its task closes; [Standing Rule 3](../../process/sprint_workflow.md#standing-rules) overrides the sub-skill's `minor (deferred)` / parking routes.

## Day Card
Objective: a local database with the approved tables, row-level security and synthetic seed; database tests pass in the gate ([Day 2 goal](../sprint01_brief.md#day-goal-map)).
Integration owner: nishPatel2003-Dev
Tasks:
- T1 | nishPatel2003-Dev | [Task 1: Schema, security and pgTAP tests](#task-1-schema-security-and-pgtap-tests)
- T2 | nishPatel2003-Dev | [Task 2: Synthetic seed and db-test gate step](#task-2-synthetic-seed-and-db-test-gate-step)
- T3 | nishPatel2003-Dev | [Task 3: Invite type, required side, yes/no RSVP](#task-3-invite-type-required-side-yesno-rsvp)
Gates that matter today: local only — no staging/production project, no cloud write (Standing Rule 2). Docker Desktop must be running (user starts it). Close gate runs all steps including `db-test`.
Blocker: Docker Desktop not running at planning (user action).

Spec: [day 02 design r1](day02_design.md), approved ([sprint log](../sprint01_log.md#entries)).
Goal owner: [brief Day Goal Map, Day 2](../sprint01_brief.md#day-goal-map)
Execution method: subagent-driven (user choice)

**Goal:** a `supabase/` project whose migration, row-level security and synthetic seed apply cleanly on a local stack, proven by pgTAP tests run from the gate.

**Architecture:** Supabase CLI local stack (Docker). One migration creates the four tables, constraints, `is_admin()`, admin-only policies and `purge_login_attempts()`. Seed is synthetic. Tests live in `supabase/tests/database/`.

**Tech Stack:** Supabase CLI `3.8.0` via `npx --yes supabase@3.8.0`, Postgres (local stack), pgTAP, Docker Desktop.

## Global Constraints

- Standing Rule 1 — Capacity: Sprint Team block; Nishal 6 h today; agents implement under his direction.
- Standing Rule 2 — Data and cloud safety: local stack only; never `supabase link`, `db push` or any command against a remote project; no auth tokens read or written; any cloud call needs explicit approval and an auth check first.
- Standing Rule 3 — Review findings: fix every finding (Minor included) in the same change set. Only two exits: a ledgered `Ruling:` with evidence the finding is wrong, or a fix the executor may not make, which becomes a `P1` backlog B-ID before the task closes.
- Standing Rule 4 — Explicit deferral: `guest_*` functions cite B-004; purge scheduling cites B-020; staging/production creation cites B-002 (cloud slice).
- Standing Rule 5 — Tick at commit: each task's checkboxes are ticked and staged in its own commit.
- Server ops: every command that starts the local stack stops it in the same command (`stop` runs even on failure); nothing left running.
- Seed and test data are synthetic: UK Ofcom drama range `+44 7700 900000`–`+44 7700 900999` only; invented surnames; no real names, numbers or emails beyond `@example.com`.
- Phone format check: `^\+[1-9][0-9]{7,14}$`. Side: `groom` | `bride`, required (design r2). Invite type: `whole_family` (invited count 1-50) | `couple` (exactly 2) | `single` (exactly 1); RSVP is `attending` yes/no only. Login-attempt retention 30 days. (T1/T2 text below predates r2; T3 supersedes it.)
- Commits carry Provenance / Rulings / Evidence; lane work merges into `nishPatel2003-Dev`'s person branch; finish with `factory branch ready`.

## Review Focus

- `anon` calling a table through PostgREST with the public key → denied even for `select` (T1 test as role `anon`).
- A signed-in non-admin user (`authenticated` without an `admins` row) → sees zero rows, cannot write (T1).
- `is_admin()` as `security definer` with a mutable `search_path` → hijack risk; `search_path` must be fixed (T1 test asserts the function setting).
- Same phone typed twice for two households → second insert fails on the unique constraint (T1).
- `db-test` failing midway → stack still stopped, exit code non-zero (T2 proof run).

---

### Task 1: Schema, security and pgTAP tests

B-002 (local slice). Owner nishPatel2003-Dev. Prerequisite: Docker Desktop running. Effort: about 2.5 h (uncertainty medium: first image pull).

**Files:**
- Create: `supabase/config.toml` (`npx --yes supabase@3.8.0 init`), `supabase/migrations/<timestamp>_core_schema.sql`, `supabase/tests/database/schema.test.sql`, `supabase/tests/database/security.test.sql`, `supabase/tests/database/purge.test.sql`
- Modify: `.gitignore` (`supabase/.temp`, `supabase/.branches`)

**Interfaces:**
- Produces: tables `public.households(id, surname, surname_key, phone_e164, side, invite_sent_at, created_at)`, `public.rsvps(household_id, attending, party_mode, headcount, updated_at)`, `public.admins(user_id, created_at)`, `public.login_attempts(id, phone_e164, client_key, succeeded, attempted_at)`; `public.is_admin() returns boolean`; `public.purge_login_attempts(retain interval default '30 days') returns integer`. Day 3 adds `guest_*` functions against these.

- [ ] **Step 1: Init** the project; add the `.gitignore` lines.
- [ ] **Step 2: Failing tests** — `schema.test.sql`: `has_table` ×4; `col_is_unique('households','phone_e164')`; check constraints reject `side='other'`, `party_mode='some'`, `fixed` with headcount 0 and 9, `whole_family` with headcount 0, phone `07700900001` (no `+`); second RSVP for the same household fails. `security.test.sql`: RLS enabled on all four tables; as role `anon`: `select` on each table throws `42501` or returns 0 rows and every insert throws; as `authenticated` with a JWT `sub` not in `admins`: 0 rows visible, insert fails; as an admin user (row in `auth.users` + `admins`): insert and select a household and RSVP succeed; `is_admin` has `search_path` set in `pg_proc.proconfig`. `purge.test.sql`: rows at 31 and 29 days old → `purge_login_attempts()` returns 1 and keeps the 29-day row; non-admin call fails.
- [ ] **Step 3: Run** `npx --yes supabase@3.8.0 start && npx --yes supabase@3.8.0 test db; rc=$?; npx --yes supabase@3.8.0 stop; exit $rc` — expected FAIL (no tables).
- [ ] **Step 4: Implement** the migration per the Interfaces block and the design's Design section; `revoke all on all tables in schema public from anon`; policies only for admins.
- [ ] **Step 5: Run** `start && db reset && test db; stop` — all PASS; nothing left running (`docker ps` shows no `supabase_` containers).
- [ ] **Step 6: Commit** `feat(db): core schema, admin-only RLS and purge function` with Provenance (B-002 local slice, day 02 plan T1), Rulings, Evidence; ticks staged.

### Task 2: Synthetic seed and db-test gate step

B-002 (local slice). Owner nishPatel2003-Dev. Prerequisite: T1 merged on the person branch. Effort: about 1.5 h (uncertainty low).

**Files:**
- Create: `supabase/seed.sql`, `supabase/tests/database/seed.test.sql`
- Modify: `factory.toml` (toml r5)

**Interfaces:**
- Consumes: T1 tables.
- Produces: seed with 6 households (3 `groom`, 2 `bride`, 1 null side), phones `+447700900001`–`+447700900006`, RSVPs for 3 of them covering `whole_family` (headcount 5), `fixed` (2) and not attending; one admin user `admin@example.com` in `auth.users` and `admins`. Day 3 tests log in as these households.

- [ ] **Step 1: Failing test** — `seed.test.sql`: 6 households; every phone matches `^\+447700900[0-9]{3}$`; 3 RSVPs with the modes above; exactly one admin.
- [ ] **Step 2: Run** the step-3 command from T1 — expected FAIL.
- [ ] **Step 3: Implement** `seed.sql` (idempotent with `db reset`).
- [ ] **Step 4: Run** — PASS.
- [ ] **Step 5: Gate step** — add `[[gate.steps]]` `db-test`: `run = "npx --yes supabase@3.8.0 start && npx --yes supabase@3.8.0 db reset && npx --yes supabase@3.8.0 test db; rc=$?; npx --yes supabase@3.8.0 stop; exit $rc"`, `timeout_seconds = 900`, not fast. Run `scripts/gate --only db-test` — GREEN. Proof of the failure path: temporarily break one assertion, `scripts/gate --only db-test` is RED and `docker ps` shows no `supabase_` containers; revert.
- [ ] **Step 6: Commit** `feat(db): synthetic seed and db-test gate step` with Provenance (B-002 local slice, T2), Rulings, Evidence; ticks staged.

### Task 3: Invite type, required side, yes/no RSVP

B-002 (local slice), design r2. Owner nishPatel2003-Dev. Prerequisite: T1-T2 on the person branch (the migration is unreleased: edit it in place). Effort: about 1.5 h (uncertainty low).

**Files:**
- Modify: `supabase/migrations/20261227000000_core_schema.sql`, `supabase/seed.sql`, `supabase/tests/database/schema.test.sql`, `supabase/tests/database/security.test.sql`, `supabase/tests/database/seed.test.sql`, `supabase/tests/database/fixes.test.sql`

**Interfaces:**
- Produces: `public.households(..., side text not null, invite_type text not null, invited_count int not null, ...)`; `public.rsvps(household_id, attending, updated_at)` — `party_mode` and `headcount` removed. Day 3 `guest_*` functions return the invite type, never `side`.

- [ ] **Step 1: Failing tests** — reject null `side`; reject `invite_type = 'group'`; `whole_family` accepts 1 and 50, rejects 0 and 51; `couple` rejects 1 and 3, accepts 2; `single` rejects 2, accepts 1; `rsvps` has no `party_mode` or `headcount` column (`hasnt_column`); seed mapping: 6 households, 3 groom and 3 bride, invite types include all three (whole family counts 5 and 4, couple 2, single 1), 3 RSVPs (two yes, one no). Rename the "non-admin" tests to "authenticated without admin role is denied".
- [ ] **Step 2: Run** `scripts/gate --only db-test` — expected RED on the new assertions.
- [ ] **Step 3: Implement** the schema and seed changes; remove the obsolete party-mode/headcount checks and their tests.
- [ ] **Step 4: Run** `scripts/gate --only db-test` and `scripts/gate --fast` — GREEN; no `supabase_` containers left.
- [ ] **Step 5: Commit** `feat(db): invite type and count on households, required side, yes/no RSVP` with Provenance (B-002 local slice, day 02 plan T3, design r2), Rulings, Evidence; ticks staged.

## Day-Objective Manual Check
Outcome to demonstrate: the local database builds from migration and seed, admins can read the seeded households, the public key cannot, and the gate's `db-test` is GREEN.
Mode: walkthrough on the local Supabase stack (no live services).
Tip: the day branch head after T2 merges.
Servers: self-contained (b): `scripts/gate --only db-test` starts and stops the stack in one step; log in the gate log directory.
Driver: e2e/smoke command — `scripts/gate --only db-test` (pgTAP suite).
Starting state: empty local stack, migrations plus synthetic seed, roles `anon`, non-admin `authenticated`, admin.
Identifiers: seeded households resolve by their synthetic `+447700900xxx` phone; no real data to mask.
Interactions: run the step; read the pgTAP output.
Assertions: `security.test.sql` passes the anon-denied and admin-allowed cases; `seed.test.sql` counts match; step PASS; no `supabase_` containers afterwards.
Evidence: sprint-log entry with expected vs actual per assertion, pass/fail, elapsed, unverified items.
Journeys: none — no browser route changes today; `guest-language-toggle` is unaffected.

## Regression Coverage

| New behavior | Regression risk | Fixture | Assertion | Gate step | Task |
|---|---|---|---|---|---|
| Table constraints | Invalid side, mode, headcount or phone accepted | `schema.test.sql` inline rows | `throws_ok` per invalid row | `db-test` | T1 |
| Admin-only access | Public key or non-admin reads guest data | `security.test.sql` roles | anon/authenticated denied, admin allowed | `db-test` | T1 |
| Login-attempt purge | Retention breaks | `purge.test.sql` aged rows | returns 1, keeps the 29-day row | `db-test` | T1 |
| Synthetic seed | Seed drifts or holds non-synthetic numbers | `seed.sql` | counts and phone pattern | `db-test` | T2 |
| Invite type and count | Wrong count for a type, missing side, guest-entered numbers return | `schema.test.sql`, `seed.test.sql` | per-type count checks, side not null, rsvps has no headcount | `db-test` | T3 |

## Close
- [ ] Close sequence (Day close in sprint_workflow_reference.md): start question; integrate; review fixes, affected suites, doc validation, `gate --fast` and first walk; walkthrough; one full gate; day-goal and regression evidence recorded separately; reruns per Close exceptions.
- [ ] Day close by the integration owner (the engagement-rsvp-day-close skill): ready person pull requests merged with merge commits, each unfinished branch carried or parked by the user's choice, records committed and pushed with `factory branch push`, the day branch merged into the sprint branch by pull request.
- [ ] Review-finding sweep: ledger and final message hold no `minor (deferred)`, `parked` or "Deferred minors" entry; every finding is fixed, an evidenced `Ruling:` that it is wrong, or a cited `P1` B-ID (Standing Rule 3). Any other entry fails the close.
- [ ] Verify plan checkboxes are ticked at task-done against ledger evidence and every task/close commit body is complete (the close only sweeps and verifies); report inherited-constraint status; every stub/seam/"later" left today cites a B-ID or brief line (Standing Rule 4); append outcome lines to the sprint log and record unfinished/carryover items.
- [ ] Day-leftover sweep (Daily Close in sprint_workflow.md): re-read the day's fact holders — ledger rulings, close-entry dispositions, new/changed backlog rows with their owner cells, docstring disclosures; every pending ruling, stale attribution and unverified item resolves to a B-ID, brief line, blocker or explicit unverified note (Standing Rule 4); nothing rides only in scratch, workspaces or conversation. Data-fact sweep: any data source or `docs/data/` doc touched today updates its `docs/data/data_sources.md` registry row in the same change.
