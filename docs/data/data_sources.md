# engagement-rsvp data sources — registry

> **Owns:** the per-source index: identifier → access state → purpose → consumers → where the facts live. States and pointers only; counts, schemas, windows and caveats live in the child doc.
> **Read when:** any task touching data, before a child doc. Confirmed query rules live in [DATA_SAFETY.md](../../DATA_SAFETY.md). Corpus: every `docs/data/` child doc is linked from a row's Facts cell below.

Used-by key: <!-- factory:slot data-used-by-key -->`guest-app` (guest site functions), `admin-app` (admin site), `migrations` (schema changes), `tests` (synthetic fixtures only).<!-- /factory:slot -->

## Sources

| Identifier | Access | Purpose | Used by | Facts |
|---|---|---|---|---|
<!-- | `schema.table` | granted | what it is for | `reference` | link to the child doc | -->

<!-- factory:slot data-registry-rows -->
| `supabase-production` | not created | Real households, RSVPs, admins, login attempts | `guest-app`, `admin-app`, `migrations` | [supabase](supabase.md) |
| `supabase-staging` | not created | Same schema with synthetic data, for previews and local development without Docker | `guest-app`, `admin-app`, `migrations`, `tests` | [supabase](supabase.md) |
<!-- /factory:slot -->

## Candidate sources (not yet live)

| Identifier | Access | Purpose | Used by | Facts |
|---|---|---|---|---|
