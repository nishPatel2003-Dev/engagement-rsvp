# Sprint 01 log

> **Owns:** Sprint 01 decisions, approvals and daily outcomes (append-only).
> **Read when:** checking a Sprint 01 decision, approval or outcome; brief: [sprint01_brief](sprint01_brief.md).

## Decisions index

| Date | Decision | Effect and owner link |
|---|---|---|
<!-- | <date> | <one line> | <owner doc/section or log row> | -->
| 2026-12-27 | Sprint 01 started: guest envelope + RSVP locally; admin site deferred | [brief](sprint01_brief.md#sprint-goal) |
| 2026-12-27 | Web gate steps self-install dependencies when missing (CI runner has none) | `factory.toml` `[[gate.steps]]`; Day 01 outcome row |

## Entries

| Date | Kind | Entry |
|---|---|---|
<!-- | <date> | Approval / revision | User approved <document/revision>; <decision reference>; <execution choice>. | -->
| 2026-12-27 | Approval / sprint start | Nishal (lead) approved sprint design r1 ("approve sprint design r1"): goal, Sprint Team (Nishal, 6 h × 5 days), Day Goal Map Days 1-5 (27-31 Dec); admin site deferred; sprint branch `sprint-01-2026-12-27`. |
| 2026-12-27 | Approval | Nishal approved day 01 design r1 and toml r3 ("approve day 1 and approve toml r3"): `web` unit, gate steps `web-test`, `web-lint`, `web-build`. |
| 2026-12-27 | Approval | Nishal approved day 01 plan r1 and toml r4 ("approve toml r4 and approve day 01 plan r1"): gate step `web-e2e` added in T2; execution method awaiting choice. |
| 2026-12-27 | Day 01 outcome | T1 (B-001) and T2 (B-003) done via subagent-driven execution, PR #1 merged into `sprint-01-day-01` at `6895e44`; task and final reviews clean, every finding fixed (no deferrals). Day goal: walkthrough `npm --prefix web run e2e` at 360×740 on `6895e44` — expected EN title, ગુજ toggle to GU title, GU kept after reload, no sideways scroll; actual all as expected, pass, 5 s; `/admin` and redirect covered by `App.test.tsx` 6/6 pass; unverified: real-phone check. Regression: `scripts/gate` on `6895e44` GREEN, full battery 8/8, 0 skips, evidence yes. CI gate-fast was RED on PR #1 (web deps not installed on the runner); fixed on the person branch by self-installing web gate steps (`38af8f8`), CI green before merge. Unfinished: none; no carry or park. Goal impact: Day 1 goal met; Day 2 unchanged. |
| 2026-12-27 | Approval | Nishal approved day 02 design r1 and toml r5 ("approve both"): local slice of B-002; gate step `db-test`. |
| 2026-12-27 | Approval | Nishal approved day 02 plan r1 ("approve day 2 run as subagents"); B-002 local slice pulled; execution subagent-driven. |
