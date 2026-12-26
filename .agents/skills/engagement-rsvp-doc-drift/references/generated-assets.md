# Generated assets

> **Owns:** generated versus authored content and the vision journey rules.
> **Read when:** a generated section may be stale, or a vision page changes.

## Generated versus authored

A generated section sits between the generator's markers (for example
`<!-- BEGIN GENERATED ... -->` / `<!-- END GENERATED ... -->`, or the archive
index markers); everything outside them is authored. Never hand-edit a
generated block, and never treat a generated instruction block in an
`AGENTS.md` as stray prose. When what a generated section shows changes,
update the authoritative facts first, then regenerate with the generator's own
command. Regeneration is always explicit, never a side effect of a gate; a
second generator run must report unchanged, and the working tree is clean
before closure.

Factory slots (`<!-- factory:slot NAME -->` … `<!-- /factory:slot -->`) are
authored project content, not generated blocks; keep the markers when editing
a slot body.

## Vision journey

Vision journey steps are the `docs/vision/` horizons (horizon tables and their
diagrams, use-case `Horizon:` lines, yardstick status): the story of where we
started, are and are heading. Keep one step per horizon in order (delivered by
a sprint, now, next, later), each saying what exists and what it proves; never
merge or drop delivered steps; when the "now" step ships, relabel it delivered.
The current-doc contract still applies inside a step.

Update any diagram in the same repair group when what it shows changes; keep
implemented-versus-planned labels truthful and diagram source renderable.
Regenerate inventories only on request.
