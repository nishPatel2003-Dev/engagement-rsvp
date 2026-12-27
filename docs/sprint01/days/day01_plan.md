# Day 01 — Web scaffold and bilingual content Implementation Plan

> Owns: Day 01 task assignment, dependencies and execution progress.
> Read when: executing or checking Day 01 tasks.
> Status: Approved; revision r1 (with toml r4); approval evidence: [sprint log](../sprint01_log.md#entries), day 01 plan r1 entry.
> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.
> **Review findings:** fix every finding, Minor included, before its task closes; [Standing Rule 3](../../process/sprint_workflow.md#standing-rules) overrides the sub-skill's `minor (deferred)` / parking routes.

## Day Card
Objective: the app skeleton builds and its tests run in the gate; EN/GU placeholder content with toggle and parity test ([Day 1 goal](../sprint01_brief.md#day-goal-map)).
Integration owner: nishPatel2003-Dev
Tasks:
- T1 | nishPatel2003-Dev | [Task 1: Scaffold, routing, lint, gate](#task-1-scaffold-routing-lint-gate)
- T2 | nishPatel2003-Dev | [Task 2: Bilingual content, toggle, parity, phone smoke](#task-2-bilingual-content-toggle-parity-phone-smoke)
Gates that matter today: none live (local only; no cloud, no publish). Close gate runs all steps.
Blocker: None

Spec: [day 01 design r1](day01_design.md), approved ([sprint log](../sprint01_log.md#entries)).
Goal owner: [brief Day Goal Map, Day 1](../sprint01_brief.md#day-goal-map)
Execution method: Awaiting choice

**Goal:** a Vite + React + TypeScript app in `web/` with guest and admin route bundles, wired into the gate, rendering all text from EN/GU JSON with a remembered toggle.

**Architecture:** one SPA; `/` lazy-loads `guest/`, `/admin/*` lazy-loads `admin/`; both use `shared/` only. `i18next` loads `web/content/en.json` and `gu.json`; `event.json` holds event settings.

**Tech Stack:** Node 24, npm, Vite (`react-ts` template), React, `react-router`, `i18next`, `react-i18next`, Vitest, Testing Library, jsdom, ESLint (flat) with `typescript-eslint` and `eslint-plugin-react-hooks`, Playwright.

## Global Constraints

- Standing Rule 1 — Capacity: Sprint Team block; Nishal 6 h today; agents implement under his direction.
- Standing Rule 2 — Data and cloud safety: local only; no Supabase, cloud write, deploy or publication today; any such call needs explicit approval and an auth check first.
- Standing Rule 3 — Review findings: fix every finding (Minor included) in the same change set. Only two exits: a ledgered `Ruling:` with evidence the finding is wrong, or a fix the executor may not make, which becomes a `P1` backlog B-ID before the task closes.
- Standing Rule 4 — Explicit deferral: placeholders cite B-017 (wording) or the brief; no unreferenced "later".
- Standing Rule 5 — Tick at commit: each task's checkboxes are ticked and staged in its own commit.
- No copy in components: every visible string is an i18n key present in both `en.json` and `gu.json` ([architecture](../../architecture/architecture.md#boundaries-and-dependencies)).
- `guest/` and `admin/` import only from `shared/`, never each other.
- Placeholder Gujarati values are filler; `meta.placeholder` is `true` in both files until B-017.
- Commits carry Provenance / Rulings / Evidence; lane work merges into `nishPatel2003-Dev`'s person branch; finish with `factory branch ready`.
- `package-lock.json` is committed; no real guest data anywhere.

## Review Focus

- Language key missing from `gu.json` but present in `en.json` → parity test fails naming the key (T2).
- Unknown stored language value (e.g. `fr`) in local storage → falls back to `en`, no crash (T2).
- Deep link `/admin/anything` on reload → admin bundle renders, not a blank page (T1).
- Nested keys (objects in JSON) differ only at depth → parity test still catches it (T2).
- 360px viewport → no horizontal scroll on the guest placeholder (T2 smoke).

---

### Task 1: Scaffold, routing, lint, gate

B-001. Owner nishPatel2003-Dev. Prerequisite: none. Effort: about 2 h (uncertainty low).

**Files:**
- Create: `web/` from `npm create vite@latest web -- --template react-ts`; `web/src/App.tsx` (router); `web/src/guest/GuestApp.tsx`; `web/src/admin/AdminApp.tsx`; `web/src/shared/` (empty index); `web/eslint.config.js`; `web/vitest.config.ts` (or `test` block in `vite.config.ts`); `web/src/test/setup.ts`
- Modify: `factory.toml` (toml r3), `.gitignore` (`web/node_modules`, `web/dist`, `web/test-results`, `web/playwright-report`)
- Test: `web/src/App.test.tsx`

**Interfaces:**
- Produces: `App` (default export, wraps `BrowserRouter`); routes `/` → `GuestApp`, `/admin/*` → `AdminApp`, both `React.lazy`; npm scripts `test` = `vitest run`, `lint` = `eslint . && tsc -b --noEmit`, `build` = `tsc -b && vite build`, `e2e` = `playwright test`.

- [ ] **Step 1: Scaffold** with the Vite `react-ts` template; install `react-router`, dev deps `vitest`, `@testing-library/react`, `@testing-library/jest-dom`, `jsdom`, `eslint-plugin-react-hooks`, `typescript-eslint`.
- [ ] **Step 2: Write failing tests** in `App.test.tsx`: `renders guest area at /` (finds `data-testid="guest-app"`); `renders admin area at /admin/households` (finds `data-testid="admin-app"`). Use `MemoryRouter` via an exported `AppRoutes` component.
- [ ] **Step 3: Run** `npm --prefix web test` — expected FAIL (components missing).
- [ ] **Step 4: Implement** `AppRoutes`, `GuestApp`, `AdminApp` (placeholder bodies with the test ids; no visible copy beyond what T2 converts to keys — use `null`-text placeholders today).
- [ ] **Step 5: Lint rule** — `no-restricted-imports` patterns: files in `src/guest/**` may not import `**/admin/**`; `src/admin/**` may not import `**/guest/**`. Prove it: a temporary import makes `npm --prefix web run lint` fail; remove it.
- [ ] **Step 6: Run** `npm --prefix web test`, `run lint`, `run build` — all PASS; `dist/` contains separate chunks for guest and admin.
- [ ] **Step 7: toml r3** — add `[[units]]` `name = "web"`, `path = "web"`, `test = "npm --prefix web test"`, `lint = "npm --prefix web run lint"`; `[[gate.steps]]` `web-test` (`npm --prefix web test`, fast), `web-lint` (`npm --prefix web run lint`, fast), `web-build` (`npm --prefix web run build`, `timeout_seconds = 300`). Run `scripts/gate --only web-test,web-lint,web-build` — expected GREEN.
- [ ] **Step 8: Commit** `feat(web): scaffold app, routes, lint boundary and gate steps` with Provenance (B-001, day 01 plan T1), Rulings, Evidence (test/lint/build/gate output); ticks staged.

### Task 2: Bilingual content, toggle, parity, phone smoke

B-003. Owner nishPatel2003-Dev. Prerequisite: T1 merged on the person branch. Effort: about 2 h (uncertainty medium: Playwright browser download).

**Files:**
- Create: `web/content/en.json`, `web/content/gu.json`, `web/content/event.json`; `web/src/shared/i18n.ts`; `web/src/shared/keyParity.ts`; `web/src/shared/LanguageToggle.tsx`; `web/playwright.config.ts`; `web/e2e/language.spec.ts`
- Modify: `GuestApp.tsx`, `AdminApp.tsx`, `main.tsx` (import i18n), `factory.toml` (toml r4)
- Test: `web/src/shared/keyParity.test.ts`, `web/src/shared/LanguageToggle.test.tsx`

**Interfaces:**
- Consumes: `AppRoutes`, `GuestApp`, `AdminApp` from T1.
- Produces: `keyParity(a: object, b: object): { missingInA: string[]; missingInB: string[] }` (dotted paths, recursive); `initI18n(): i18n` with languages `en`, `gu`, storage key `rsvp.lang`, fallback `en`; `LanguageToggle` (buttons labelled from keys `lang.en` / `lang.gu`, `aria-pressed` on the active one); `event.json` shape `{ "eventDate": "2027-02-11", "rsvpDeadline": "2027-02-03", "city": "Surat, Gujarat", "venue": null, "address": null, "time": null }`.

- [ ] **Step 1: Failing tests** — `keyParity` returns `missingInB: ["guest.title"]` for `{guest:{title:"x"}}` vs `{guest:{}}`; returns empty arrays for identical nested shapes; `en.json` vs `gu.json` parity is empty (real files). `LanguageToggle`: clicking `gu` changes `guest.title` text and sets `localStorage["rsvp.lang"] = "gu"` and `document.documentElement.lang = "gu"`; a stored `fr` falls back to `en`.
- [ ] **Step 2: Run** `npm --prefix web test` — expected FAIL.
- [ ] **Step 3: Implement** content files (keys: `meta.placeholder`, `lang.en`, `lang.gu`, `guest.title`, `guest.subtitle`, `admin.title`; Gujarati values are filler), `keyParity`, `initI18n`, `LanguageToggle`; render toggle and `guest.title` in `GuestApp`, `admin.title` in `AdminApp`.
- [ ] **Step 4: Run** `npm --prefix web test` and `run lint` — PASS.
- [ ] **Step 5: Phone smoke** — install `@playwright/test`, `npx --prefix web playwright install chromium`; `playwright.config.ts` project `phone` 360×740 with `webServer` running `vite preview` on a fixed free port; `language.spec.ts`: load `/`, read `guest.title`, click ગુજ, text differs, reload keeps Gujarati, `scrollWidth <= 360`. Run `npm --prefix web run e2e` — PASS. toml r4: add `[[gate.steps]]` `web-e2e` (`npm --prefix web run e2e`, not fast, `timeout_seconds = 300`); `scripts/gate --only web-e2e` GREEN.
- [ ] **Step 6: Commit** `feat(web): bilingual content, language toggle and parity test` with Provenance (B-003, T2), Rulings, Evidence; ticks staged.

## Day-Objective Manual Check
Outcome to demonstrate: guest placeholder at `/` switches EN ↔ GU and keeps the choice on reload; `/admin` renders the admin placeholder; gate web steps GREEN.
Mode: walkthrough on the local preview build (no live services).
Tip: the day branch head after T2 merges.
Servers: self-contained (b): Playwright `webServer` starts and stops `vite preview` in the same run; log in Playwright output.
Driver: Playwright, `npm --prefix web run e2e`.
Starting state: local build, no data, route `/`, guest role.
Identifiers: none (no records today).
Interactions: open `/`; click ગુજ; reload; open `/admin`.
Assertions: title text changes after the click; Gujarati persists after reload; admin test id visible; no horizontal scroll at 360px.
Evidence: sprint-log entry with expected vs actual per assertion, pass/fail, elapsed, unverified items.
Journeys: none registered yet — today records `guest-language-toggle` as the first journey id.

## Regression Coverage

| New behavior | Regression risk | Fixture | Assertion | Gate step | Task |
|---|---|---|---|---|---|
| Route split | Admin or guest route stops rendering | `MemoryRouter` | `App.test.tsx` finds both test ids | `web-test` | T1 |
| Guest/admin import boundary | Cross-import slips in | lint config | `no-restricted-imports` fails lint | `web-lint` | T1 |
| Key parity | Key missing in one language | inline objects + real JSON | `keyParity.test.ts` | `web-test` | T2 |
| Language toggle + persistence | Toggle or storage breaks | jsdom localStorage | `LanguageToggle.test.tsx` | `web-test` | T2 |
| Phone layout | Horizontal scroll at 360px | preview build | `language.spec.ts` `scrollWidth` | `web-e2e` | T2 |

## Close
- [ ] Close sequence (Day close in sprint_workflow_reference.md): start question; integrate; review fixes, affected suites, doc validation, `gate --fast` and first walk; walkthrough; one full gate; day-goal and regression evidence recorded separately; reruns per Close exceptions.
- [ ] Day close by the integration owner (the engagement-rsvp-day-close skill): ready person pull requests merged with merge commits, each unfinished branch carried or parked by the user's choice, records committed and pushed with `factory branch push`, the day branch merged into the sprint branch by pull request.
- [ ] Review-finding sweep: ledger and final message hold no `minor (deferred)`, `parked` or "Deferred minors" entry; every finding is fixed, an evidenced `Ruling:` that it is wrong, or a cited `P1` B-ID (Standing Rule 3). Any other entry fails the close.
- [ ] Verify plan checkboxes are ticked at task-done against ledger evidence and every task/close commit body is complete (the close only sweeps and verifies); report inherited-constraint status; every stub/seam/"later" left today cites a B-ID or brief line (Standing Rule 4); append outcome lines to the sprint log and record unfinished/carryover items.
- [ ] Day-leftover sweep (Daily Close in sprint_workflow.md): re-read the day's fact holders — ledger rulings, close-entry dispositions, new/changed backlog rows with their owner cells, docstring disclosures; every pending ruling, stale attribution and unverified item resolves to a B-ID, brief line, blocker or explicit unverified note (Standing Rule 4); nothing rides only in scratch, workspaces or conversation. Data-fact sweep: any data source or `docs/data/` doc touched today updates its `docs/data/data_sources.md` registry row in the same change.
