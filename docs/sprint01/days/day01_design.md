# Day 01 Design
> Owns: Day 01 selected scope and acceptance criteria.
> Read when: planning or implementing Day 01.
> Status: Approved; revision r1; approval evidence: [sprint log](../sprint01_log.md#entries), day 01 design r1 entry.

Goal owner: [brief Day Goal Map, Day 1](../sprint01_brief.md#day-goal-map)
Journey: [Sprint Goal](../sprint01_brief.md#sprint-goal); advances [H1](../../vision/vision.md#delivery-horizons) (foundation for the guest flow).
Available capacity: Nishal 6 h (agents implement; about 1 h reserved for review, walkthrough and day close).
Selected scope: B-001 (scaffold `web/`, `web` unit and gate steps, README build/run pointer via toml); B-003 (i18n with `en.json`, `gu.json`, `event.json`, toggle, parity test). Non-goals: Supabase, login, design tokens, fonts, story sections, admin.
Inherited constraints: [architecture](../../architecture/architecture.md#overview) (React + Vite + TypeScript, one app, guest `/` and admin `/admin` as separate bundles, content JSON) — gap, no code: task 1; [design-system](../../architecture/design-system.md#design-style-source) approved libraries (`react-i18next` + `i18next` today; others land with their day) and "no copy in components" — gap: task 2; [boundaries](../../architecture/architecture.md#boundaries-and-dependencies) (`guest/` and `admin/` import only `shared/`) — gap: task 1 lint rule.
Acceptance and constraints:
- `npm --prefix web ci`, `test`, `lint` (ESLint + `tsc --noEmit`) and `build` pass; `scripts/gate` runs `web-test`, `web-lint`, `web-build` GREEN.
- `/` shows a placeholder guest screen and `/admin` an admin placeholder, loaded as separate lazy bundles.
- The EN | ગુજ toggle switches every visible string; the choice survives reload (local storage).
- The parity test fails when a key exists in only one of `en.json` / `gu.json` (shown by a test that feeds mismatched fixtures).
- A Playwright smoke at 360×740 toggles language and asserts the text changes.
Dependencies / risks:
- toml r3 needs approval before the gate steps are added (Option A below).
- Playwright needs a one-time Chromium download (local only).
- Gujarati placeholder text is filler until B-017; it is marked as placeholder in the JSON.
Options requiring user decision: None (toml r3 approved: unit `web`, path `web`, test `npm --prefix web test`, lint `npm --prefix web run lint`; gate steps `web-test` fast, `web-lint` fast, `web-build`).
Design:
- Layout: `web/` from the Vite `react-ts` template; `web/src/{guest,admin,shared}/`; `web/content/{en,gu,event}.json`; `web/e2e/` for Playwright (moved to root `e2e/` later only if the architecture says so — today it stays under `web/` so one `package.json` owns it).
- Routing: `react-router` with `/` → `guest/`, `/admin/*` → `admin/`, each `React.lazy`.
- i18n: `shared/i18n.ts` initialises `i18next` with both JSON files; `LanguageToggle` in `shared/`; `<html lang>` follows the language.
- Tests: Vitest + Testing Library (jsdom) for units; parity test in `shared/i18n.test.ts`; Playwright config with a 360×740 project.
- Lint: ESLint flat config with `typescript-eslint`, `react-hooks`, and `no-restricted-imports` blocking `guest` ↔ `admin` imports.
