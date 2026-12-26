# R2 — Questions, seats and presets

Ask in grouped turns. Every turn: show the defaults, an example answer and your
recon-based recommendation; "use defaults" accepts all of them. Validate each
answer immediately and re-ask only the failed field.

## Turn 1 — project, contributor pool, sprint

| Field | Default | Example | Rule |
|---|---|---|---|
| Project name | repo directory name | `My App` | non-empty |
| Slug | name in kebab-case | `my-app` | `^[a-z0-9]+(-[a-z0-9]+)*$`; prefixes every project skill (`<slug>-bootstrap`) |
| Description | none | `A short one-line description of the app.` | one line |
| Contributors | at least one (the user) | `Jane Doe, jdoe, lead, 6` | name, GitHub handle (unique), role, hours/day (default 6) |
| Sprint days | 5 | `10` | positive whole number |
| Default hours/day | 6 | `5` | positive number |

The pool is everyone who may work on the project; the Sprint Team is picked at each
sprint kickoff. Roles:

- **developer** — implements tasks and reviews peers' work.
- **lead** — plans sprints and days, owns scope and priorities, approves designs and plans.
- **reviewer** — reviews and signs off work; does not own planning.
- **approver** — gives approvals that need authority (cloud writes, publication, scope changes).

## Turn 2 — model pins

Run `opencode models` (or ask the user to paste its output). Only models it lists
will work; a typo makes that seat fail at dispatch.

| Seat (`[models]` key) | Does |
|---|---|
| `researcher` | read-only recon: finds files, facts, evidence |
| `general` | chores: builds, tests, lint, git |
| `coder_lite` | complete-spec edits in 1–2 files |
| `coder` | multi-file integration from a prose plan |
| `coder_strong` | design judgment, risky refactors, subtle bugs |
| `reviewer_lite` | reviews lite diffs |
| `reviewer` | reviews standard diffs |
| `reviewer_strong` | reviews strong / high-risk diffs |

Default preset (use any model IDs `opencode models` lists):

| Seat | GitHub Copilot |
|---|---|
| researcher, general, coder_lite | `github-copilot/claude-haiku-5.5` |
| reviewer_lite | `github-copilot/claude-sonnet-5.5` |
| coder, reviewer | `github-copilot/claude-sonnet-5.5` |
| coder_strong, reviewer_strong | `github-copilot/claude-opus-5.5` |

Use the exact `provider/model` strings `opencode models` prints (provider IDs differ per install).

## Turn 3 — units and modules

Propose `[[units]]` from recon (`name`, `path`, `test`, optional `lint`), marking
unproven commands; the user confirms or edits. Zero units is allowed for a docs-only repo.

| Module | Enable when | Adds |
|---|---|---|
| `data-safety` | the project queries or writes data stores | query policy, dry-run/cost cap, evidence log, write approval, data registry |
| `frontend-design-system` | there is a UI | design-system doc skeleton |
| `cloud-deploy` | the project deploys to a cloud | deployment doc, deploy workflow skeleton |

Modules can be added later with `factory module add <name>`.

## Turn 4 — security and Superpowers

- Sensitive data classes (default none). Examples: `customer PII`, `VINs`,
  `credentials`, `telematics`, `precise location`, `pricing`.
- Superpowers mode: **vendor** (default; the pinned release is copied into
  `.agents/skills/`, needs network at init) or **external** (the user installs the
  harness plugin; do not use both).

## Turn 5 — install options

- Context docs: recon's seed candidates as `--context PATH` (globs allowed).
- `--adopt` when recon found existing docs (recommended then; files are kept, never overwritten).
- Git hook: recommend **yes** (`--install-hook`): the gate runs before every push.
  If `git config core.hooksPath` is already set, ask before adding `--replace-hook`.
