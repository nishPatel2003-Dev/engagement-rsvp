# Supabase data source

> **Owns:** the Supabase source family (`supabase-production`, `supabase-staging`): tables, data classes and retention.
> **Read when:** touching the schema, migrations, `guest_*` functions or anything reading guest data. Query rules: [DATA_SAFETY.md](../../DATA_SAFETY.md).

Status: proposed; neither project exists yet. Schema owner: [architecture](../architecture/architecture.md#overview).

| Table | Holds | Data class |
|---|---|---|
| `households` | phone (E.164), surname, side (groom/bride, required, admin-only), invite type, invited count, invite sent time | guest PII |
| `rsvps` | one per household: attending (yes/no), updated time | guest PII by linkage |
| `admins` | admin allow-list emails | credentials-adjacent; admin only |
| `login_attempts` | phone or client identifier, time, outcome | guest PII; deleted after 30 days |

Staging holds the same schema with synthetic data only.
