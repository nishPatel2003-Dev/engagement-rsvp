# engagement-rsvp architecture

> **Owns:** the system structure — repository layout, code units and their boundaries, runtime components and data flow.
> **Read when:** adding or moving code, choosing where a change belongs, or checking a unit's dependencies.

## Overview

<!-- factory:slot architecture-overview -->
**Proposed; no code exists yet.** One React single-page app (Vite + TypeScript)
served as static files from Cloudflare Pages, with two route areas: the **guest
site** (`/`) and the **admin site** (`/admin`), split into separate bundles. Data
lives in Supabase (free tier) Postgres.

- **Guest flow:** the guest opens a WhatsApp link, enters phone number and
  surname; a database function `guest_login` normalises the phone to E.164
  (`+44…`, `+91…`), compares the surname case-insensitively and on a match
  returns a short-lived token scoped to that household. The guest sees its invite (type
  wording, never the side) and answers only yes or no for its own household
  through `guest_*` functions, which refuse writes after the deadline.
- **Brute-force protection:** `guest_login` records failed attempts per phone
  and per client; 5 failures within 15 minutes lock that phone or client out for
  15 minutes. The guest sees a neutral "try again later"; correct details are
  refused while locked; failures never reveal whether phone or surname was wrong.
  Admins see active lockouts and can clear them.
- **Admin flow:** admins sign in with Supabase Auth (email); only users on the
  admin allow-list can read or write tables. Admins manage households (the
  required, admin-only `side`: groom or bride; the invite type and invited
  count), view the per-household attending-count dashboard with filters, export CSV in the browser, and per household generate a
  `wa.me/<phone>?text=<message + link>` invite link and record when it was sent.
- **Content:** all text comes from `content/en.json` and `content/gu.json`
  (identical keys), switched by a language toggle; event settings (dates,
  deadline, venue) from `content/event.json`. Files are bundled, so an edit is a
  rebuild and redeploy, not a code change.
- **Data model:** `households` (surname, phone, side groom/bride required,
  `invite_type` `whole_family` / `couple` / `single`, `invited_count`: admin-entered
  1-50 for whole family, fixed 2 for couple and 1 for single, invite sent time),
  `rsvps` (one per household: attending yes/no, updated time), `admins`,
  `login_attempts`.
- **Roles:** only **guest** (public key plus a household token, through `guest_*`
  functions) and **admin** (Supabase login listed in `admins`). Anything else,
  including a Supabase login not in `admins`, gets no access; sign-up is disabled.
- **Privacy:** row-level security denies the public key all table access; guests
  reach data only through the `guest_*` functions.
<!-- /factory:slot -->

## Layout

Documentation paths follow `factory.toml` `[layout]`: docs `docs/`, process `docs/process/`, backlog `docs/process/backlog.md`, in-flight specs `docs/superpowers/`, archive `archive/`, skills `.agents/skills/`.

No code units are declared yet; add `[[units]]` entries to `factory.toml`.

<!-- factory:slot architecture-layout -->
Proposed: `web/` is the React app (`src/guest/`, `src/admin/`, `src/shared/` for
UI components, i18n and phone normalisation; `content/` for the JSON files);
`supabase/` holds migrations, RLS policies, database functions and a synthetic-only
seed; `e2e/` holds Playwright journeys.
<!-- /factory:slot -->

## Boundaries and dependencies

<!-- factory:slot architecture-boundaries -->
- `guest/` and `admin/` import from `shared/`, never from each other.
- Guest code calls only `guest_*` database functions; table access is admin-only.
- `guest_*` functions never return `side`, other households' data, or lockout
  detail beyond "locked".
- No guest-identifying data in the repo, logs or analytics; the seed is synthetic.
- No copy in components: every string is an i18n key present in both language files.
<!-- /factory:slot -->

## Decisions

<!-- factory:slot architecture-decisions -->
Owner of all: the project lead.

1. One React + Vite + TypeScript app, guest `/` and admin `/admin` as separate bundles — simpler than two deployments.
2. Supabase free tier — Postgres, RLS, auth and database functions at no cost.
3. Cloudflare Pages static hosting — free, unlimited bandwidth.
4. Server-side phone + surname login, no OTP — vision principle 2.
5. Lockout after 5 failed logins in 15 minutes, per phone and per client — blocks guessing without paid OTP; numbers tunable.
6. `wa.me` click-to-chat invites — vision principle 6.
7. Per-language JSON content with identical keys, enforced by a test — vision principle 5.
8. Household `side` (groom/bride, required) is admin-only data — guests never see it.
9. Invite type and invited count are admin data; guests only answer yes or no — the number is set once by the hosts.
<!-- /factory:slot -->
