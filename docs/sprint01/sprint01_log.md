# Sprint 01 log

> **Owns:** Sprint 01 decisions, approvals and daily outcomes (append-only).
> **Read when:** checking a Sprint 01 decision, approval or outcome; brief: [sprint01_brief](sprint01_brief.md).

## Decisions index

| Date | Decision | Effect and owner link |
|---|---|---|
<!-- | <date> | <one line> | <owner doc/section or log row> | -->
| 2026-12-27 | Sprint 01 started: guest envelope + RSVP locally; admin site deferred | [brief](sprint01_brief.md#sprint-goal) |
| 2026-12-27 | Web gate steps self-install dependencies when missing (CI runner has none) | `factory.toml` `[[gate.steps]]`; Day 01 outcome row |
| 2026-12-28 | Invite type set by admins; guests answer yes/no only; side required | [vision](../vision/vision.md#product-principles), [architecture](../architecture/architecture.md#overview); intake row in Entries |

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
| 2026-12-28 | Intake | Lead approved intake plan r3 ("approve plan r2 and for single person invites it would just be a neutral we invite you to our engagement"): r2 plus a single-person invite type. Written: vision principles 3-4 and H1 row; architecture data model, roles, decision 9; supabase.md tables. Handed off (backlog-items): B-007, B-008, B-009, B-010 rescoped; B-018 dropped (yes/no RSVP leaves no guest names to collect); B-026 invite-type copy; B-027 injection guards (P1). Options: item 1 A (sprint design R2 at next planning); items 2-3 B (Day 2 schema fixed before close via day 02 design r2); Supabase staging timing undecided. |
| 2026-12-28 | Approval | Nishal approved day 02 design r2 ("commit intake and approve day 2 design r2"): invite type and invited count on households, side required, yes/no RSVP. |
| 2026-12-28 | Approval | Nishal approved day 02 plan r2 ("approve day 2 plan r2"): adds T3; execution subagent-driven. |
