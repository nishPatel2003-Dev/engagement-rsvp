# engagement-rsvp backlog

> **Owns:** the engagement-rsvp backlog — open, deferred and pulled items, their IDs and their status.
> **Read when:** backlog review/grooming, sprint planning, raising a follow-up, or checking where an item went.
> Sprint briefs reference backlog IDs and do not copy item text.

The Source / owner / tracking column names each item's origin and owner.

## How the backlog is used

- After user approval of the daily plan, record newly selected sprint pulls in the brief by B-ID and set Status `Pulled` and Pulled into `sprintNN`.
- Follow the [shared workflow](sprint_workflow.md). Each morning may propose any goal-aligned item that fits the active brief's Sprint Team capacity and dependencies. Finalize new sprint pulls only after user approval of the daily plan; proposed selection is not a commitment. Existing sprint pulls need not be scheduled today.
- Daily designs/plans reference B-ID slices; they are not another backlog or a new global status. Completing a slice does not close its parent. Oversize work, carryover and changed commitments require user choices, not automatic rollover.
- Follow-ups raised during a sprint are added as new B-IDs.
- Epics (E-xx) group user stories (US-xx); B-IDs remain the only pull unit.
- At sprint close, unfinished pulled items return to `Open`.
- Done items are deleted from the backlog; their B-IDs must be cited in the commit and in that sprint's `sprintNN_log.md`.
- Merged or deleted B-IDs are never reused; the merge or removal is recorded in the sprint log.
- The backlog records current pending work only. Change history, resolved overlaps and resolved conflicts live in the active sprint's log; when no sprint is active, they go to git commit messages.

**Status:** `Open`, `Pulled`, `Deferred`, `Unresolved`.

### Priority and timing (proposed)

Best-guess grooming judgements, not commitments. Judge proposed priority against the [vision](../vision/vision.md#delivery-horizons)'s delivery horizons, its [yardstick](../vision/vision.md#yardstick), its [product principles](../vision/vision.md#product-principles) and the active sprint brief's sprint goal; none is automatic scope. **Priority:** `P1` needed for the current horizon's exit evidence, the next integration or the next demo; `P2` improves quality against the yardstick; `P3` nice-to-have or exploratory. **Timing:** the current sprint; the following sprint; an earlier carry-over that reads as the current sprint onward; `Later`; `Parked` = Deferred, Unresolved or scope-boundary items. A timing value is a plan, not a pull: only `Status = Pulled` plus `Pulled into sprintNN` records an approved pull. Pulls into the active sprint are added only after daily-plan approval; a timing range marks an item whose deferred sub-scope continues later.

## Epics

The future state is the [vision](../vision/vision.md).

| Epic | Outcome | User stories | Priority | Timing |
|---|---|---|---|---|

Add one row per epic as `E-NN <epic name>` with its outcome, story range, priority and timing.

## US-NN — <story title>

This section is a template: copy it once per user story, replacing `NN` with the next number (IDs are never reused), and put each B-item row in the table.

> As a <role>, I want <capability>, so that <benefit>.
> **Epic:** E-NN — **Proposed priority:** P1–P2 · **Proposed timing:** current sprint → Later.

| ID | Item | Type | Status | Pulled into | Related | Priority | Size | Timing | Source / owner / tracking |
|---|---|---|---|---|---|---|---|---|---|

Row form: `B-NNN` (the next unused number), the item with its done-when condition, Type, Status `Open`, Priority `P1`–`P3`, Size, Timing, and the origin with date and owner.

Item types: `bug`, `decision`, `follow-up`. Raise items with the backlog-items skill.
