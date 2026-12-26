# engagement-rsvp data safety

> **Owns:** the query and data-access policy — auth check, dry-run gate, cost cap, in-memory raw data, evidence log, and the approval rules for writes, DDL, destinations and publication.
> **Read when:** any query, data-source or data-access work, or any run that reads or writes data outside the local tree. General security rules: [security and compliance](docs/process/security_and_compliance.md).

This file holds rules only. Per-run evidence lives in a local, gitignored data
evidence log (`DATA_SAFETY_LOG.md`, section 5). Source-specific facts live in the
[data registry](docs/data/data_sources.md) and its child docs.

## 1. Query policy

- Read-only baseline: metadata and schema inspection, dry runs and SELECTs are
  standing-allowed. No DDL/DML, no destination tables, no publication without
  approval (section 6).
- Dry-run the exact query first and refuse to execute when the estimate exceeds the
  cost cap (section 3).
- Classify every read as metadata / dry run, synthetic fixture, aggregate production
  read, or in-memory row pull. Say "no production data read" only when true.
- Use half-open windows ending at a frozen as-of date; never a moving "today".
- Prefer free metadata endpoints (table size, last-modified, partitioning) to
  scanning queries.
- An incompatible-region or cross-boundary join is a blocker, not permission to copy
  data.
- Before any production execution record the query location, billing or account
  context, scan estimate, cost cap and authorised fields.

## 2. Auth check

Before the first data or cloud call of a session, check authentication with the
provider's own status command. If it is missing or expired, ask the user to log in
manually and wait. Never read, copy or reuse browser cookies, tokens or credential
files. Report auth failures plainly.

## 3. Dry-run and cost cap

- Default per-job cost cap: <!-- factory:slot data-cost-cap -->not applicable (Supabase free tier has no per-query billing); the cap is zero agent queries against production<!-- /factory:slot -->
- Every production job runs with the cap set on the job itself, not only checked up
  front.
- A raised cap or a dated exception needs explicit user approval and is recorded
  below with its basis; the cap value lives only in this section.

<!-- factory:slot data-cap-exceptions -->none<!-- /factory:slot -->

## 4. Raw data stays in memory

Sensitive data classes (guest PII, credentials) stay in memory: no CSV,
spreadsheet or parquet exports, no uploads, no maps or dumps committed. Displays
and reports show aggregates only. Never commit real data samples; use synthetic
fixtures.

## 5. Evidence log

- After each run append job IDs, scanned/billed amounts, the run account and the
  acceptance summary to the local `DATA_SAFETY_LOG.md` (gitignored; private
  evidence). Record the run that fills any query cache.
- The sprint log carries only the acceptance outcome and a pointer, never raw
  evidence.
- At sprint close the log is renamed with the sprint and moved beside that sprint's
  archived docs; it stays untracked.

## 6. Approval for writes, DDL, destinations and publication

Explicit user approval is required before any write, object-creating or altering
DDL, destination change, grant, publication or other item in
`[security].approval_required`. Plan approval is not that approval. An approval
names its scope (objects, dataset or location) and applies only to it; the dry-run
gate, cost cap and evidence logging apply unchanged to approved writes. Dated
exceptions live below with their scope.

<!-- factory:slot data-write-exceptions -->none. Any agent write to staging or production needs per-use approval; local Supabase is open for development.<!-- /factory:slot -->

## 7. Validation commands

<!-- factory:slot data-validation-commands -->
Planned (once `web/` and `supabase/` exist): `supabase db reset` (local migrations
and synthetic seed); `supabase test db` (pgTAP tests of row-level security and the
`guest_*` functions: lockout, deadline, no `side` leak); `npm --prefix web test`.
Offline against local by default; staging runs are opt-in and a skipped staging run
is not a pass.
<!-- /factory:slot -->

## 8. Confirmed rules by source

<!-- factory:slot data-source-rules -->
- **supabase-production:** agents never query or write it; only admins through the
  admin site. Real guest data never enters the repo, logs, tests or chat. The admin
  CSV export is a product feature admins run themselves; agents never produce, open
  or commit an export. No point-in-time recovery on the free tier: admins download a
  CSV weekly before the freeze (backup approach to confirm).
- **supabase-staging:** synthetic data only; agent writes need approval; never copy
  production data into it.
- **Both:** service-role keys are never used in the browser or committed; the browser
  gets only the anon key, limited by row-level security.

Status: proposed; verify once the projects exist.
<!-- /factory:slot -->
