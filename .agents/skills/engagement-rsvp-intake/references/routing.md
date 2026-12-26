# Intake routing

Each extracted item goes to exactly one owner. Intake writes only vision slots, brief
blockers, sprint-log decisions and owner-doc slots; everything else is delegated with the
approved wording and the source tag `intake YYYY-MM-DD: <label>` (the label is chosen by
the user; no paths or links).

| Kind | Routes to | How |
|---|---|---|
| Direction change | [vision](../../../../docs/vision/vision.md) slots (horizons, principles, yardstick) | proposed slot edit; approved before any sprint change it implies |
| New request, idea or bug | backlog via the [engagement-rsvp-backlog-items skill](../../engagement-rsvp-backlog-items/SKILL.md) (delegate) | dedupe, new B-ID, Source `intake YYYY-MM-DD: <label>` |
| Change to an existing B-ID | its backlog row via the backlog-items skill and [grooming](../../engagement-rsvp-backlog-grooming/SKILL.md) rules (delegate) | status, priority or scope change; quote as evidence |
| Blocker for the active sprint | active brief `Current blockers` | one blocker line linking its B-ID |
| Decision and rationale | active sprint log, dated decision entry | no active sprint: commit body only |
| System fact | owning slot: [architecture](../../../../docs/architecture/architecture.md), [environments](../../../../docs/operations/environments.md), [data sources](../../../../docs/data/data_sources.md) | slot edit only, never framework text |
| Security or compliance concern | P1 B-ID via the backlog-items skill (plus a `[security]` config proposal for a new data class) | never edit framework security text |
| Team change | the [engagement-rsvp-team-change skill](../../engagement-rsvp-team-change/SKILL.md) (delegate) | not handled in intake |
| Not routable | "Not routed" list: quote, reason, suggested owner | the user decides per item: route (where), Unresolved B-ID, or drop; nothing is written until decided |

## Sprint impact options

An item affects the active sprint if it touches a pulled B-ID, blocks a Day Goal or
today's task, changes sprint-goal direction, or changes capacity (team-change skill).

- **A Absorb**: always offered; the next morning planning fits it in.
- **B Swap scope**: drop or defer a pulled B-ID slice from the next morning, via the
  [planning-sprint-day skill](../../engagement-rsvp-planning-sprint-day/SKILL.md).
- **C Replan sprint**: the vision edit is approved first, then the replan kickoff runs in
  a new session.
- **D Stop the line**: only for a correctness, security or data-safety risk to in-flight
  work.

Offer A plus at least one of B, C or D. Approved options take effect from the next
morning planning; today's plan continues unless D. Intake records the decision (sprint
log, brief blocker) and hands off; it never edits day designs or plans, the Day Goal Map
or pulls. No active sprint or a Draft brief: no impact check; the plan notes "considered
at next sprint kickoff".
