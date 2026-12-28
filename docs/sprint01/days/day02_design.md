# Day 02 Design
> Owns: Day 02 selected scope and acceptance criteria.
> Read when: planning or implementing Day 02.
> Status: Approved; revision r2; approval evidence: [sprint log](../sprint01_log.md#entries), day 02 design r2 entry.

Goal owner: [brief Day Goal Map, Day 2](../sprint01_brief.md#day-goal-map)
Journey: [Sprint Goal](../sprint01_brief.md#sprint-goal); advances [H1](../../vision/vision.md#delivery-horizons) (data layer for login and RSVP).
Available capacity: Nishal 6 h (agents implement; about 1.5 h reserved for review, walkthrough and day close).
Selected scope (r2: invite type and invited count on households, side required, yes/no RSVP — [intake](../sprint01_log.md#entries)): B-002, local slice only — `supabase/` project, schema migration for `households`, `rsvps`, `admins`, `login_attempts`, row-level security, synthetic seed, pgTAP tests, gate step `db-test`. Non-goals: creating the staging or production projects (B-002 cloud slice stays open, needs approval), `guest_*` functions and lockout logic (Day 3, B-004), admin screens, scheduling the login-attempt purge (B-020).
Inherited constraints: [architecture](../../architecture/architecture.md#overview) data model and privacy (RLS denies the public key all table access; side admin-only) — gap: task 1; [supabase](../../data/supabase.md) tables and data classes, login attempts kept 30 days — gap: task 1 (purge function), scheduling B-020; [DATA_SAFETY](../../../DATA_SAFETY.md) synthetic seed only, no agent writes outside local — gap: task 2; [environments](../../operations/environments.md) local Supabase via CLI in Docker — Docker Desktop not running at planning (blocker until the user starts it).
Acceptance and constraints:
- `supabase start` then `supabase db reset` applies migrations and seed locally without errors.
- pgTAP (`supabase test db`) proves: the four tables and their constraints exist; RLS is enabled on all four; the `anon` and `authenticated` roles without an admin row cannot select, insert, update or delete any row; a user listed in `admins` can read and write `households` and `rsvps`; one RSVP per household holding only `attending` and `updated_at`; `side` required, `groom` or `bride`; `invite_type` required, `whole_family`, `couple` or `single`; `invited_count` 1-50 for `whole_family`, exactly 2 for `couple`, exactly 1 for `single`; phone stored once per household in E.164 form.
- `purge_login_attempts()` deletes rows older than 30 days (tested).
- `scripts/gate` runs `db-test`, which starts the local stack, resets, tests and stops it in one step (nothing left running); verdict GREEN.
- Seed holds synthetic households only, using the UK Ofcom drama range `+44 7700 900xxx`; no real names or numbers.
Dependencies / risks:
- Docker Desktop must be running (user action); first `supabase start` pulls images (several minutes, one-off).
- `db-test` is slow (stack start/stop), so it is not a fast step and does not run in CI (no Docker there); CI keeps web steps only.
- Supabase CLI pinned as `npx supabase@3.8.0` in commands; no root `package.json`.
Options requiring user decision: None (toml r5 approved: gate step `db-test` = `npx --yes supabase@3.8.0 start && npx --yes supabase@3.8.0 db reset && npx --yes supabase@3.8.0 test db; rc=$?; npx --yes supabase@3.8.0 stop; exit $rc` (not fast, `timeout_seconds = 900`), and add `supabase/.temp`, `supabase/.branches` to `.gitignore`).
Design:
- `supabase/config.toml` from `supabase init`; `supabase/migrations/<timestamp>_core_schema.sql`; `supabase/seed.sql`; `supabase/tests/database/*.test.sql`.
- Tables: `households` (`id` uuid pk, `surname` text not null, `surname_key` generated lower(trim(surname)), `phone_e164` text unique not null with check `^\+[1-9][0-9]{7,14}$`, `side` text not null check groom/bride, `invite_type` text not null check whole_family/couple/single, `invited_count` int not null with the per-type checks, `invite_sent_at` timestamptz, `created_at`); `rsvps` (`household_id` pk fk cascade, `attending` bool not null, `updated_at` maintained by trigger); `admins` (`user_id` uuid pk fk `auth.users`, `created_at`); `login_attempts` (`id` bigint identity, `phone_e164` text null, `client_key` text null, `succeeded` bool, `attempted_at` timestamptz default now(), index on (`phone_e164`, `attempted_at`) and (`client_key`, `attempted_at`)).
- Security: revoke all table privileges from `anon`; RLS on all tables; `is_admin()` (security definer, `search_path` fixed) checks `admins` for `auth.uid()`; admin policies on `households`, `rsvps`, `admins` (read only), `login_attempts` (read, delete); no policies for anyone else.
- `purge_login_attempts(retain interval default '30 days')` returns deleted count; callable by admins only.
