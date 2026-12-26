# engagement-rsvp environments

> **Owns:** the environments the project runs in, how to choose between them, and the rules for runs, deploys and writes against each.
> **Read when:** running a job, deploying, choosing an environment, or doing any write outside the local tree. Approval rules: [security and compliance](../process/security_and_compliance.md).

## Environments

| Environment | Purpose | Writes allowed | Approval needed |
|---|---|---|---|
<!-- | local | development and tests | yes | no | -->

<!-- factory:slot environments-table -->
| local | Development and tests: Vite dev server plus either a local Supabase (CLI, Docker) with synthetic seed data or, without Docker, the staging Supabase project (synthetic data only) | yes | no |
| preview | Cloudflare Pages preview per branch, connected to the separate staging Supabase project with synthetic data only | yes (synthetic data) | no for data; deploys come from git pushes |
| production | The live site guests use, connected to the production Supabase project with real guest data | admin site only | yes: deploys (merge to main), migrations, bulk data edits or deletes, anything that publishes |
<!-- /factory:slot -->

## Choosing an environment

<!-- factory:slot environments-selection -->
Default: **local**. The Supabase target is set only by build environment variables
(`VITE_SUPABASE_URL`, `VITE_SUPABASE_ANON_KEY`), configured per environment in
Cloudflare Pages and never committed. Local development uses a local Supabase by
default; without Docker, the developer sets `VITE_SUPABASE_*` in `web/.env.local`
(gitignored) to point at staging, never production. Only the project lead changes
production settings; agents never point a local build at production.
<!-- /factory:slot -->

## Run and deploy procedures

<!-- factory:slot environments-procedures -->
None exist yet. Planned: scaffold, then `npm --prefix web run dev` with
`supabase start` (or staging); migrations via `supabase db push` to staging, then
production after approval; deploy by merging to main (Cloudflare Pages builds
production); after a deploy, check the production URL loads, a test login is refused
cleanly, and the admin dashboard totals are unchanged.
<!-- /factory:slot -->

## Operational limits

Actions needing prior approval (from `factory.toml` `[security]`): cloud writes, publication, destructive data ops.

<!-- factory:slot environments-limits -->
Free-tier limits (verify the vendors' current pages before relying on them):

- **Supabase free:** 2 active projects (staging, production). A project pauses after
  about 7 days without activity: production needs a weekly keep-alive or a manual
  resume before invites go out. Small database/storage limits, ample for a guest
  list; photos are bundled with the site, not stored in Supabase.
- **Cloudflare Pages free:** a monthly build limit and a per-file size limit; compress
  photos and animation frames.
- **Cost:** none; anything paid needs the couple's approval (vision principle 6).
- **Freeze window:** no production deploys or migrations from the RSVP deadline
  (3 Feb) to the day after the event, except fixes for bugs that block guests.
<!-- /factory:slot -->
