# engagement-rsvp vision

> **Owns:** the product vision for engagement-rsvp — problem, principles, delivery horizons and yardstick; the direction every sprint goal is judged against.
> **Read when:** setting or grooming a sprint goal, judging backlog priority and timing, or checking what a deliverable is for.



## Problem and users

<!-- factory:slot vision-problem -->
A couple's engagement needs a simple, mobile-first RSVP site for invited
households, many of them in the UK and India. Invites go out on WhatsApp; guests
confirm attendance per household; the hosts need one place to manage the guest
list, send invites and track responses, on free or near-free resources with no
per-message SMS, OTP or messaging-API costs.

- **Guests:** one household per invite, opening the site on a phone from a
  WhatsApp link; reading in English or Gujarati.
- **Hosts/admins:** the couple; they manage guests and households, send invites
  and review responses.
- **Why now:** the engagement is on 11 Feb 2027 and RSVPs close on 3 Feb 2027.
  Final wording is not confirmed, so the site ships with placeholder content that
  is replaced without code changes.
<!-- /factory:slot -->

## Product principles

Rules that decide trade-offs. Backlog priority and sprint goals are checked against these.

<!-- factory:slot vision-principles -->
1. **Mobile-first, responsive.** Every guest screen is designed for a phone and
   still works on desktop. → UI changes are verified at phone width first.
2. **Phone number plus a light check.** A guest enters a phone number on the guest
   list and the household surname (case-insensitive); both must match. No codes,
   no accounts. → No OTP/SMS cost; accepted risk: someone knowing both can access
   that household.
3. **Household is the unit.** One invite and one RSVP per household. Admins set
   the invite type: whole family (the admin enters the number of people), couple
   (sa-jode, always 2) or single (1). → Guests never enter a number; when a
   household attends, the dashboard counts its invited number, per household and
   in total.
4. **One RSVP, editable.** The guest answers yes or no, then sees the thank-you /
   save-the-date screen; no second RSVP is created, but an Update RSVP button
   changes the answer until the deadline. → Updates overwrite the household's single
   record; admins see the latest answer.
5. **Bilingual, data-driven content.** All guest-facing text comes from
   per-language JSON files (English, Gujarati) with identical keys, switched by a
   language toggle. → No hard-coded copy; a key missing in either language is a
   defect; wording changes are JSON edits only.
6. **Free-tier first; click-to-chat invites.** Hosting and database use free
   tiers; invites go out as admin-sent WhatsApp click-to-chat (`wa.me`) links with
   a pre-filled message, never a paid messaging API. → Any paid service needs the
   couple's approval.
7. **Guest data stays private.** Phone numbers, surnames and responses are visible
   only to admins. → Nothing guest-identifying is committed, logged publicly or
   shown to other guests.
<!-- /factory:slot -->

## Delivery horizons

Ordered horizons from the current one outwards. The backlog's Timing column and every sprint's Journey line refer to these rows.

| Horizon | Outcome | Exit evidence |
|---|---|---|
<!-- | H1 — Proof of concept | <one-sentence outcome> | <observable evidence the horizon is reached> | -->

<!-- factory:slot vision-horizons -->
| H1 — First live version | Guest site (phone + surname login, yes/no RSVP against the admin-set invite, thank-you / Update RSVP, EN/GU toggle, form locked after 3 Feb 2027) and admin site (household CRUD with side and invite type, per-household attending-count dashboard, CSV export, per-household click-to-chat invite link with sent status), all on placeholder JSON content | A listed test household logs in on a phone viewport, submits and updates in both languages; an unlisted number or wrong surname is refused; the dashboard and CSV count the household's invited number when it answers yes |
| H2 — Event-ready | Confirmed event wording in English and Gujarati; a quick sequential send flow for invite links | Every guest screen renders the final copy with no missing keys in either language; an admin sends invites to a list of test households back to back |
| H3 — Later | Photo sharing; reminders; optional paid WhatsApp Cloud API only if the couple approves its cost | Each item delivered as its own approved backlog item |
<!-- /factory:slot -->

## Yardstick

<!-- factory:slot vision-yardstick -->
- **Bar:** on a phone, a listed household finishes its RSVP from the WhatsApp
  link in under 60 seconds; an unlisted number or wrong surname is refused; every
  guest screen renders fully in both languages; the CSV export matches the
  dashboard.
- **Who rules:** the couple (project lead plus partner).
- **Evidence:** a walkthrough at phone viewport with test data, plus a GREEN gate.
  A claim without a demo doesn't count.
<!-- /factory:slot -->
