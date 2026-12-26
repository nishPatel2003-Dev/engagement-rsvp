# engagement-rsvp data sources — registry

> **Owns:** the per-source index: identifier → access state → purpose → consumers → where the facts live. States and pointers only; counts, schemas, windows and caveats live in the child doc.
> **Read when:** any task touching data, before a child doc. Confirmed query rules live in [DATA_SAFETY.md](../../DATA_SAFETY.md). Corpus: every `docs/data/` child doc is linked from a row's Facts cell below.

Used-by key: <!-- factory:slot data-used-by-key -->TODO(bootstrap): define the consumer labels used in the Used by column (for example batch, serving, offline analysis, reference, candidate).<!-- /factory:slot -->

## Sources

| Identifier | Access | Purpose | Used by | Facts |
|---|---|---|---|---|
<!-- | `schema.table` | granted | what it is for | `reference` | link to the child doc | -->

<!-- factory:slot data-registry-rows -->TODO(bootstrap): add one row per source (above) and one child doc per source family in this directory, each linked from a Facts cell.<!-- /factory:slot -->

## Candidate sources (not yet live)

| Identifier | Access | Purpose | Used by | Facts |
|---|---|---|---|---|
