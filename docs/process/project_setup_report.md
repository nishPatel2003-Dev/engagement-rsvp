# engagement-rsvp project setup

> **Owns:** how this repo was set up by the factory bootstrap — units, commands, gate steps, modules, security posture, docs map, setup approvals and open setup questions.
> **Read when:** onboarding, changing factory.toml, or checking why a setup choice was made.

## Sources

| Source (`[bootstrap] context` or chat) | Facts it supplied | Sections that cite it |
|---|---|---|
| Chat interview with the project lead (no intake docs; `context = []` intentional) | Problem, guests and hosts, event and deadline, login model, party sizes, bilingual JSON content, React, click-to-chat invites, side, lockout, hosting, design brief, operations choices, retention | All sections |
| Legacy baseline `README.md` | Factory-generated only; no project facts | Backlog (migration item) |
| Repo recon (inline; greenfield) | No code, manifests, data stores or deploy config; modules already enabled | toml, architecture |

## Units

| Unit | Path | Test | Lint | Evidence |
|---|---|---|---|---|
| none yet | — | — | — | No code exists; `web` unit is planned in the backlog (US-02) |

## Gate steps

| Step | Command | Fast | Source (CI / team) |
|---|---|---|---|
| none yet | — | — | Added with the `web` unit |

Built-in steps: see `scripts/gate`.

## Modules

| Module | Enabled | Why |
|---|---|---|
| frontend-design-system | yes | Guest and admin UI; owner doc [design-system](../architecture/design-system.md) |
| data-safety | yes | Guest PII in Supabase; owner doc [DATA_SAFETY.md](../../DATA_SAFETY.md) |

## Security posture

- Sensitive data classes, forbidden paths, approval-required actions: `factory.toml` `[security]`.
- Rules: [security and compliance](security_and_compliance.md).
- Recon hazards found: none (no tracked secret-pattern files).

## Docs map

| Fact | Owner doc |
|---|---|
| Vision, principles, horizons, yardstick | [vision](../vision/vision.md) |
| Architecture, boundaries, decisions | [architecture](../architecture/architecture.md) |
| Look and feel, components, animation rules | [design-system](../architecture/design-system.md) |
| Environments and procedures | [environments](../operations/environments.md) |
| Data sources and sensitivity | [data_sources](../data/data_sources.md), [supabase](../data/supabase.md), [DATA_SAFETY.md](../../DATA_SAFETY.md) |
| Backlog | [backlog](backlog.md) |

## Setup approvals

| Section | Revision | User decision | Date |
|---|---|---|---|
| Vision | r4 | "approve vision r4 and approve toml r1" | 2026-12-26 |
| factory.toml | r1 | "approve vision r4 and approve toml r1" | 2026-12-26 |
| Architecture | r2 | "approve architecure R2" | 2026-12-26 |
| Design system | r2 | "approve design r2" | 2026-12-26 |
| Operations | r2 | "approve ops r2" | 2026-12-26 |
| Data | r1 | "approve both" | 2026-12-26 |
| factory.toml | r2 | "approve both" | 2026-12-26 |
| Boundaries | r1 | "approve boundries r1" | 2026-12-26 |
| Backlog | r1 | "approve backlog" | 2026-12-26 |

## Open questions

Each open setup question is an Open `decision` item in the [backlog](backlog.md): extra RSVP fields (US-02); production keep-alive and go-live date (US-04); photos, doodle artist and reference video (US-05).

## Next step

First-sprint kickoff: [OpenCode Sprint Kickoff](sprint_workflow_templates.md#opencode-sprint-kickoff).
