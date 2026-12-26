# R1 — Preflight and recon

All commands here are read-only. Quote each command's real output; never read
credential stores, cookies, tokens, `.env` or `*.pem` files.

## Preflight

| Check | Command | Pass | On fail |
|---|---|---|---|
| Repo root | `git rev-parse --show-toplevel` | equals the current directory | `cd` to the root, or `git init` for a new project (ask first) |
| Clean tree | `git status --porcelain` | empty | ask the user to commit or stash first, so the install is one reviewable commit |
| bash | `bash --version` | prints a version | macOS/Linux have it; Windows needs Git Bash or WSL |
| Python | `python3 -c "import sys; print(sys.version_info >= (3, 11))"` | `True` | install Python 3.11+ |
| uv | `uv --version` and `uvx --version` | both print | install uv (https://docs.astral.sh/uv/) |
| git | `git --version` | prints | install git |
| Network | `git ls-remote https://github.com/nishPatel2003-Dev/software-factory HEAD` | prints a SHA | VPN / proxy / sign-in; the user authenticates, you never handle tokens |
| Existing factory | `ls factory.toml .factory/manifest.json` | both missing (`.factory/setup-skill.json` alone is this skill's install record) | **stop**: offer `factory doctor`, `factory refresh --dry-run` (old scripts), `factory legacy scan --write` (pre-existing docs and code), `factory module add <m>`, `factory superpowers sync`; never re-init |

Report the table with a PASS/FAIL column; continue only when every row passes or
the user explicitly accepts a WARN (for example a dirty tree they will commit later).

## Recon

Look, don't run builds or tests. Cite path and line (or command output) for every finding.

| Look for | Where | Proposal |
|---|---|---|
| Existing docs | `README.md`, `AGENTS.md`, `docs/`, `.github/copilot-instructions.md` | any of them present -> `--adopt` (kept, listed; pre-existing docs and code recorded as legacy INFO) |
| Units | `pyproject.toml`, `package.json` (scripts), `pom.xml`, `build.gradle*`, `go.mod`, `Cargo.toml`, `Makefile`, CI files under `.github/workflows/` | one `[[units]]` per buildable directory with its real test and lint commands; a command not seen in a build file or CI is `unproven` |
| UI | `package.json` with react/vue/angular/svelte, `src/app`, `*.css` design tokens | `frontend-design-system` |
| Data stores | SQL files, BigQuery/Postgres/Snowflake clients, ORM models, `dbt_project.yml` | `data-safety` |
| Cloud deploy | `Dockerfile`, `cloudbuild.yaml`, `app.yaml`, Terraform, Helm, deploy workflows | `cloud-deploy` |
| Seed docs | design docs, specs, ADRs, briefs (`*.md`, `*.txt`) | `--context PATH` each (copied to `docs/intake/` for the bootstrap) |
| Sensitive data hints | schemas or fixtures mentioning customers, VINs, locations, telematics | candidate `sensitive_data_classes` (never open real data files) |

Present recon as a table: finding, evidence, proposal, proven/unproven.
