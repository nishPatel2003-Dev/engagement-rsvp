# Bootstrap interview guide

One section per turn. For each: draft from recon evidence, ask only what the
evidence cannot answer, present the draft as `<section> rN`, take explicit
approval of that revision, then write it. Keep the setup report's Setup
approvals table in the session as you go (section, revision, the user's words
verbatim, date) and write the report from it; a changed draft is a new
revision and needs new approval.

Paths below are from the repo root. Slot = the body of the named `factory:slot` block.

| # | Section | Ask for | Writes to |
|---|---|---|---|
| 1 | Vision | problem and why now; users/stakeholders | `docs/vision/vision.md` slot `vision-problem` |
| | | product principles (4-8, each with its consequence) | slot `vision-principles` |
| | | delivery horizons (current / next / later, observable outcome) | slot `vision-horizons` |
| | | yardstick: metric or acceptance bar, who rules, what evidence counts | slot `vision-yardstick` |
| | | one-line project context | `AGENTS.md` slot `project-context`; `README.md` slot `overview` |
| 2 | Architecture | components, interactions, contracts, data flow | `docs/architecture/architecture.md` slot `architecture-overview` |
| | | layout beyond `[[units]]` | slot `architecture-layout`; `README.md` slot `layout-rows` |
| | | unit dependencies, interfaces, what never crosses | slot `architecture-boundaries` |
| | | standing decisions (decision, reason, owner) | slot `architecture-decisions` |
| 2a | Design system | style/token source of truth | `docs/architecture/design-system.md` slot `design-style-source` |
| | | colour roles | slot `design-colour-roles` |
| | | type scale and fonts | slot `design-type` |
| | | app shell (navigation, layout frame) | slot `design-shell` |
| | | shared components | slot `design-components` |
| | | guardrails (what never ships) | slot `design-guardrails` |
| | | how a UI change is verified | slot `design-verification` |
| 3 | Operations | environments, write rules, approvals | `docs/operations/environments.md` slot `environments-table` |
| | | default environment and selection rule | slot `environments-selection` |
| | | run / schedule / deploy procedures that exist today | slot `environments-procedures`; build commands to `README.md` slot `build-and-run` |
| | | cost, quota, schedule, single-flight limits | slot `environments-limits` |
| | | how a day goal is walked (driver, URL/CLI) | `docs/process/day_goal_walkthrough.md` slot `walkthrough-driver` |
| 4 | Data | one row per source: owner, access mode, sensitivity class | `docs/data/data_sources.md` slot `data-registry-rows` |
| | | used-by key (which unit/doc uses a source) | slot `data-used-by-key` |
| | | per-source rules | `DATA_SAFETY.md` slot `data-source-rules` |
| | | default cost cap and its exceptions | slots `data-cost-cap`, `data-cap-exceptions` |
| | | approved write exceptions, or none | slot `data-write-exceptions` |
| | | validation commands (dry-run, checks) | slot `data-validation-commands` |
| | | sensitivity classes and forbidden paths | `factory.toml` `[security]` (approved in recon; re-confirm) |
| 5 | Boundaries | sibling repos, record-only trees, uncommitted outputs | `AGENTS.md` slot `boundaries` |
| | | project security/compliance rules, or "none" | `docs/process/security_and_compliance.md` slot `security-project` |
| | | extra reading-matrix rows, or none | `AGENTS.md` slot `matrix-rows` |
| | | other top-level docs, the setup report | `AGENTS.md` slot `index` |
| 6 | Backlog | epics (`E-NN`), user stories (`US-NN`), items `B-NNN` from 001 | `docs/process/backlog.md` tables, per its format |

## Rules per section

- **Vision:** current direction only; no sprint history, no people names.
- **Architecture:** current state; describe what exists, mark proposals as such.
- **Data:** describe by class and owner, never by sample rows, real
  identifiers or credentials. If a source needs login, the user logs in.
  Fill only the `data-*` slots above; the module owns the rest of those docs.
- **Backlog:** IDs are sequential and never reused. Every open question from any
  section becomes a B-ID (Status `Open`, proposed priority/timing). Status is
  never `Pulled` — pulls happen at the team's first sprint kickoff.
- **Deferral:** the user may defer a slot; leave its `TODO(bootstrap)` body and
  raise a B-ID to fill it.
