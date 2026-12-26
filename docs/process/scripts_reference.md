# Scripts Reference

> **Owns:** what each script in `scripts/` does, who runs it and when, and the rule each doc check enforces.
> **Read when:** running or debugging a script, reading a doc-check finding, or onboarding to the factory tooling.

All scripts need only Python 3.11+ (standard library) and read `factory.toml`. Run them
from the repo root in bash (macOS/Linux; Git Bash or WSL on Windows). Gate flags,
verdicts and evidence rules: [One-shot regression gate](../../README.md#one-shot-regression-gate).
Terms: [glossary](glossary.md).

## Main commands

| Script | What it does | Who runs it, when |
|---|---|---|
| `gate` | Bash entry point for the gate: finds Python 3.11+ and runs `gate.py`; refuses non-bash shells. | Developers and agents, at day close and before push |
| `gate.py` | The regression gate. Runs commit-body check, secrets scan, doc check, the project steps from `factory.toml`, then the skip report. Verdict GREEN (0), RED (1), usage error (2) or INCOMPLETE (3), plus an evidence summary. Only a clean, full, GREEN run in the primary checkout is evidence. | Same |
| `gate_common.py` | Gate helpers: runs each step into its own log, enforces timeouts, stops hung processes, detects primary checkout vs worktree and a dirty tree. | Used by `gate.py` |
| `gate_cache.py` | Optional per-step PASS cache keyed on `cache_paths`; a step that skipped any test is never cached. | Used by `gate.py` |
| `unittest_skips.py` | Runs a unittest suite and records skipped tests so the gate can mark the run INCOMPLETE. | Project gate steps |
| `doc_check.py` | Runs every rule in `doc_tools/` and reports FAIL, WARN or INFO. `--only CHECK` runs one; `--json` lists findings. | Agents before handoff; the gate |
| `backlog_scan.py` | One line per backlog item, so agents never load the whole backlog. `--id`, `--full`, `--status` select rows. | Agents, when planning or grooming |
| `check_commit_bodies.py` | Every commit carries `Provenance:`, `Rulings:` and `Evidence:` lines; an `intake:` commit also needs `Intake-approved-by: <handle>` naming a lead or approver in `factory.toml` as of the commit's parent. These checks prevent accidental use by non-leads; they are not authentication (handles can be self-asserted), so repo access and PR review remain the control. | Pre-push hook, gate, CI |
| `move_paths.py` | Moves files from a path map and rewrites every link that pointed at them. | Agents, at sprint close (archiving) |
| `lane_bootstrap.py` | `setup`/`teardown <lane-dir>`: links `[lanes] links` paths from a worktree to the primary checkout; only ever removes links. | The parallel-plan-execution skill |
| `factory refresh` | CLI, not a script: updates unedited factory scripts after a CLI upgrade; `--dry-run` previews. | Developers, after upgrading the CLI |
| `factory team` | CLI, not a script: `list`, `add`, `set`, `remove` edit the contributor pool in `factory.toml`; sprint changes go through the team-change skill. | Developers, when the team changes |
| `factory whoami` | CLI, not a script: resolves your handle (`gh`, then `git config github.user`, then `FACTORY_USER`; never prompts) and role; `--require lead,approver` exits 2 for anyone else. `factory intake whoami` is the intake skill's alias. | Skills, before a role-gated step |
| `factory branch` | CLI, not a script: `sprint`, `day`, `ready`, `check`, `status`, `push`, `prune` run the sprint branch flow ([branching](branching.md)). | Leads, integration owners and every contributor |
| `branch_guard.py` | Branch names, the shared-file rule (`check`, also run by CI on person-branch pull requests) and the pre-push branch guard (`pre-push`). | `factory branch`, the pre-push hook, CI |
| `hooks/pre-push` | Git hook running the branch guard (no direct pushes to main, sprint or day branches) and the commit-body check before every push. | Git, automatically |

## Doc checks (`doc_tools/`)

| File | Rule it enforces |
|---|---|
| `headers.py` | Every current doc opens with **Owns:** and **Read when:**; the README links every doc folder. |
| `links.py` | No broken links or anchors. |
| `budgets.py` | Size limit per doc, so agents read little. Overrides: `[budgets]` in `factory.toml`. |
| `legacy_baseline.txt` | Legacy baseline: pre-existing files, docs and code (`relpath<TAB>reason`; a `dir/` entry covers everything under it) every check but secrets reports as INFO, counted as "N legacy". A file the factory created listed there FAILs. Written by `factory init` and `factory legacy scan --write` (files created after install need `--include-new`); only shrinks. |
| `navigation.py` | Each AGENTS.md reading-matrix row stays within its reading budget. |
| `policy.py` | A rule or number has one owner doc; elsewhere links to it rather than restating it. |
| `history_markers.py` | No history in current docs: dates, commit hashes, people's names, deleted B-IDs. |
| `sprint_refs.py` | No stale sprint or day references outside the active sprint. |
| `prose.py` | The same rule for code comments and docstrings. |
| `archive.py` | Closed sprints and delivered plans live in the archive, not the live docs. |
| `consistency.py` | Backlog, sprint brief and sprint log agree (pulls, follow-ups, log rows). |
| `backlog.py` | Backlog table parser used by the scan and the consistency checks. |
| `sprint_team.py` | A planned brief has a Sprint Team table; every member is in the contributor pool. |
| `secrets.py` | No credential-like strings or `[security] forbidden_paths` files; never prints the value. |
| `slots.py` | Bootstrap slots are well formed; no `TODO(bootstrap)` outside a slot. |
| `skills.py` | Skill name matches its folder, uses the project prefix and a "Use when…" description. |
| `required_docs.py` | Framework docs exist, plus the docs of enabled modules. |
| `table_integrity.py` | No blank line splitting a markdown table. |
| `filler.py` | Counts filler phrases; report only. |
| `ratchet.py` | Severity per check: a clean check FAILs on any new problem. |
| `allowlist.py` | Reads the allowlist files; every exception needs a reason. |
| `config.py` | Reads `factory.toml` exactly as the installer does. |
| `findings.py` | Shared result format for all checks. |

The `*_allowlist.txt` files ship empty; `people.txt` is generated from the contributor pool
for `history_markers.py`.

## Fixing a finding

- **FAIL**: blocks the gate; fix the doc or code it names, or add a reasoned allowlist entry.
- **WARN**: usually size; trim duplicated or copied text, then move content to its owner
  doc; raising a budget needs approval.
- **INFO**: no action (for example unfilled bootstrap slots before bootstrap).
