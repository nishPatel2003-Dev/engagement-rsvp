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
| E-01 Foundation | Scaffold, Supabase, i18n, CI and gate in place | US-01, US-02 | P1 | H1 |
| E-02 Guest journey | A household opens the envelope, scrolls the invitation and RSVPs in EN/GU | US-01, US-02 | P1 | H1 |
| E-03 Admin site | Admins manage households, invites and responses | US-03, US-04 | P1 | H1 |
| E-04 Design and assets | The site feels like the couple's own scrapbook | US-05 | P1 | H1 → H2 |
| E-05 Operations and data care | Production stays up, backed up and privacy-compliant | US-04 | P2 | H1 → H2 |
| E-06 Docs and setup follow-ups | Setup gaps closed | US-06 | P3 | H1 → H2 |

Add one row per epic as `E-NN <epic name>` with its outcome, story range, priority and timing.

## US-01 — Envelope login

> As a guest, I want to open the envelope with my phone number and surname, so that only my household gets in.
> **Epic:** E-01, E-02 — **Proposed priority:** P1 · **Proposed timing:** H1.

| ID | Item | Type | Status | Pulled into | Related | Priority | Size | Timing | Source / owner / tracking |
|---|---|---|---|---|---|---|---|---|---|
| B-002 | Supabase: migrations, RLS, synthetic seed, pgTAP tests; staging and production projects created (needs approval). Done when `supabase test db` passes locally | follow-up | Pulled | sprint01 |  | P1 | M | H1 | bootstrap 2026-12-26 / project lead |
| B-004 | Envelope gate and `guest_login`: phone normalisation, surname match, lockout after 5 failures in 15 minutes, neutral errors. Done when pgTAP and e2e cover each case | follow-up | Open |  |  | P1 | M | H1 | bootstrap 2026-12-26 / project lead |
| B-027 | Injection guards, standing check on every input-handling day: typed parameters only and no dynamic SQL from guest input (pgTAP hostile-input test); no `dangerouslySetInnerHTML` or `eval` (lint rule); `wa.me` phone and text URL-encoded; CSV cells starting with `= + - @` neutralised. Done when each guard has its test | follow-up | Open |  | B-004, B-009, B-010, B-011 | P1 | — | H1 | intake 2026-12-28: invite-type-rsvp |
| B-005 | Celebratory stop-motion envelope entrance with reduced-motion cut. Done when walked at phone width with motion on and off | follow-up | Open |  |  | P2 | M | H1 | bootstrap 2026-12-26 / project lead |

## US-02 — Scroll invitation and RSVP

> As a guest, I want to scroll through the invitation and submit or update my household's RSVP in English or Gujarati, so that I can respond easily on my phone.
> **Epic:** E-01, E-02 — **Proposed priority:** P1 · **Proposed timing:** H1.

| ID | Item | Type | Status | Pulled into | Related | Priority | Size | Timing | Source / owner / tracking |
|---|---|---|---|---|---|---|---|---|---|
| B-006 | Scroll story sections 1-4 and 6 with Polaroid placeholders. Done when walked at 360px in both languages | follow-up | Open |  |  | P1 | L | H1 | bootstrap 2026-12-26 / project lead |
| B-007 | RSVP section: yes/no answer to the admin-set invite (type wording shown, no number entry), save, thank-you, Update RSVP, deadline lock. Done when e2e covers submit, update and locked | follow-up | Open |  |  | P1 | M | H1 | bootstrap 2026-12-26 / project lead |
| B-017 | Final EN/GU wording and venue, address, time. Done when no placeholder keys remain | follow-up | Open |  |  | P2 | S | H2 | bootstrap 2026-12-26 / project lead |
| B-026 | Invite-type copy: keys `invite.wholeFamily` (Gujarati sarvo phrase), `invite.couple` (Gujarati sa-jode phrase), `invite.single` (neutral "we invite you to our engagement"); Gujarati text supplied by the couple; English never translates sa-jode literally (neutral couple line, final wording by the couple). Done when all three render in both languages | follow-up | Open |  | B-007, B-009, B-017 | P2 | — | H1 | intake 2026-12-28: invite-type-rsvp |
| B-025 | Later: photo sharing, reminders, optional paid WhatsApp Cloud API (cost approval needed) | follow-up | Open |  |  | P3 | L | H3 | bootstrap 2026-12-26 / project lead |

## US-03 — Households and invites

> As a admin, I want to manage households and their side and send WhatsApp click-to-chat invites, so that every household gets its link.
> **Epic:** E-03 — **Proposed priority:** P1 · **Proposed timing:** H1.

| ID | Item | Type | Status | Pulled into | Related | Priority | Size | Timing | Source / owner / tracking |
|---|---|---|---|---|---|---|---|---|---|
| B-008 | Admin sign-in and allow-list; household CRUD with surname, phone, side and invite type, asking the family size (numbers only, 1-50) for whole family (couple fixed 2, single 1); lockout view and clear. Done when e2e covers each | follow-up | Open |  |  | P1 | M | H1 | bootstrap 2026-12-26 / project lead |
| B-009 | Per-household `wa.me` link with bilingual pre-filled message worded by invite type, and sent status. Done when the link opens WhatsApp with the message | follow-up | Open |  |  | P1 | S | H1 | bootstrap 2026-12-26 / project lead |
| B-024 | Sequential bulk-send flow for invite links | follow-up | Open |  |  | P2 | M | H2 | bootstrap 2026-12-26 / project lead |

## US-04 — Responses and data care

> As a admin, I want to see headcount per household and totals, export CSV, and keep the data safe, so that we can plan the event.
> **Epic:** E-03, E-05 — **Proposed priority:** P1 · **Proposed timing:** H1.

| ID | Item | Type | Status | Pulled into | Related | Priority | Size | Timing | Source / owner / tracking |
|---|---|---|---|---|---|---|---|---|---|
| B-010 | Dashboard: invited count per household counted when it answers yes, totals, side filter, CSV export. Done when CSV totals match the dashboard | follow-up | Open |  |  | P1 | M | H1 | bootstrap 2026-12-26 / project lead |
| B-019 | Keep production Supabase from pausing (weekly keep-alive) and confirm the go-live date | decision | Open |  |  | P2 | S | H1 | bootstrap 2026-12-26 / project lead |
| B-020 | Backup approach (weekly admin CSV before the freeze) and guest-data deletion 90 days after the event | follow-up | Open |  |  | P2 | S | H2 | bootstrap 2026-12-26 / project lead |

## US-05 — Our scrapbook

> As a couple, I want the site to feel like our own scrapbook with our photos and art, so that guests think it feels like us.
> **Epic:** E-04 — **Proposed priority:** P1 · **Proposed timing:** H1 → H2.

| ID | Item | Type | Status | Pulled into | Related | Priority | Size | Timing | Source / owner / tracking |
|---|---|---|---|---|---|---|---|---|---|
| B-011 | Design tokens, fonts, paper and tape textures, base components and design lint guardrails. Done when the lint fails on a raw colour | follow-up | Open |  |  | P1 | M | H1 | bootstrap 2026-12-26 / project lead |
| B-012 | Check every font renders all Gujarati copy | follow-up | Open |  |  | P2 | S | H1 | bootstrap 2026-12-26 / project lead |
| B-013 | Couple supplies photos (open: who, when) | decision | Open |  |  | P2 | S | H2 | bootstrap 2026-12-26 / project lead |
| B-014 | Three-city doodle set (Surat, Anand, London): who draws it | decision | Open |  |  | P2 | M | H2 | bootstrap 2026-12-26 / project lead |
| B-015 | Bobble-head art and frames from real photos | follow-up | Open |  |  | P3 | M | H2 | bootstrap 2026-12-26 / project lead |
| B-016 | Reference video: add it or describe key frames | decision | Open |  |  | P2 | S | H1 | bootstrap 2026-12-26 / project lead |

## US-06 — Setup follow-ups

> As a project lead, I want the setup gaps closed, so that docs stay accurate.
> **Epic:** E-06 — **Proposed priority:** P3 · **Proposed timing:** H1 → H2.

| ID | Item | Type | Status | Pulled into | Related | Priority | Size | Timing | Source / owner / tracking |
|---|---|---|---|---|---|---|---|---|---|
| B-021 | Migrate legacy docs: `README.md` | follow-up | Open |  |  | P3 | S | H2 | bootstrap 2026-12-26 / project lead |
| B-022 | README has no overview/layout/build-and-run slots: add the content after B-001 | follow-up | Open |  |  | P3 | S | H1 | bootstrap 2026-12-26 / project lead |
| B-023 | Re-render approval lists in `environments.md` and `security_and_compliance.md` from `factory.toml` | follow-up | Open |  |  | P3 | S | H1 | bootstrap 2026-12-26 / project lead |

Item types: `bug`, `decision`, `follow-up`. Raise items with the backlog-items skill.
