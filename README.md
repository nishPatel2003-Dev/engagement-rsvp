# engagement-rsvp

<!-- factory:begin readme -->

## Documentation entry points

Organised by what you are trying to do; each links the document that owns the fact.

- **Understand the system**: [architecture](docs/architecture/architecture.md); UI look and feel in [design-system](docs/architecture/design-system.md)
- **Find data or add a query**: [data-source registry](docs/data/data_sources.md), [data safety](DATA_SAFETY.md)
- **Deploy or choose an environment**: [environments](docs/operations/environments.md)
- **Security and compliance**: [security_and_compliance](docs/process/security_and_compliance.md)
- **Scripts and terms**: [scripts reference](docs/process/scripts_reference.md), [glossary](docs/process/glossary.md)
- **Plan and track work**: [agentic development overview](docs/process/agentic_development_overview.md), [sprint workflow](docs/process/sprint_workflow.md), [templates](docs/process/sprint_workflow_templates.md), [execution and close reference](docs/process/sprint_workflow_reference.md), [backlog](docs/process/backlog.md)
- **Branches and pushes**: [sprint branching](docs/process/branching.md) — work on your person branch (`factory branch ready` delivers it); main changes once per sprint
- **Current sprint**: follow the [active-sprint route](AGENTS.md#reading-matrix)
- **Future direction**: [vision](docs/vision/vision.md)
- **Look up history**: [archive index](archive/README.md) — closed sprints and delivered designs, not current guidance
- **Agent guidance**: [AGENTS.md](AGENTS.md)

## Verification

Run the smallest relevant suite from the root; all must pass, and a skip is not a pass.
Shipped scripts need Python ≥3.11 (stdlib only).

```sh
# no units declared yet: add [[units]] to factory.toml
python3 scripts/doc_check.py
python3 scripts/check_commit_bodies.py
```

## One-shot regression gate

`scripts/gate` (bash; Git Bash or WSL on Windows) runs `scripts/gate.py`, which owns the behaviour:

```sh
scripts/gate [--fast | --only ID[,ID...]] [--skip ID[,ID...]] [--force-fail-step ID]
```

Battery order: preflight guards `commit-bodies` and `secrets` (a failure aborts the run:
remaining steps `NOTRUN`, partial summary, exit 1); `doc-check` (not a guard: a doc failure
has its own close exception); the project steps from `[[gate.steps]]` in `factory.toml`, in
file order (enabled modules' steps are merged there at install); `skip-report` last.

Project steps:
- none yet: add `[[gate.steps]]` to `factory.toml`.

- `--fast`: built-ins plus steps with `fast = true`, for mid-day wide checks; never the
  day-close battery; not combinable with `--only`.
- `--only`: the named steps in battery order; `skip-report` always joins.
- `--skip ID[,ID...]` (repeatable): records each planned step SKIP "skipped by request
  (denied)" — for an explicit user denial only; the run is INCOMPLETE, never GREEN.
  `skip-report` cannot be skipped.
- `--force-fail-step ID`: flips one step to FAIL to show the red path.
- Step keys: `name`, `run`, `fast`, optional `timeout_seconds` (positive int; on expiry the
  step's process tree is killed and it FAILs "timed out after Ns") and `cache_paths`.
- Verdicts and exits: GREEN 0 (`full battery` only for an unfiltered run); RED 1 (a step
  failed or a guard aborted); usage/config error 2; INCOMPLETE 3 (nothing failed but a
  planned step or a test was skipped).
- Skips: every step's test skips are collected (unittest via
  `python3 scripts/unittest_skips.py -s <dir>`, which writes to `GATE_SKIPS_OUT`; pytest
  with or without `-q`, `-rs` names the skips). A skip is never a pass: it makes the verdict INCOMPLETE unless its test id
  matches a reasoned entry (`step<TAB>regex<TAB>reason`) in `scripts/gate_skips_allowlist.txt`.
  Pytest output the gate cannot read (no summary or progress lines) is skip status
  unknown: INCOMPLETE; run pytest with `-rs`.
  A step whose `run` disables pytest's terminal reporter (`-p no:terminal`) is a config
  error (exit 2) before anything runs: skip detection needs that output.
- Outside a git checkout the checkout reads unknown and `commit-bodies` is SKIP, so the
  verdict is INCOMPLETE. The commit-body range starts at `[commits] since` in
  `factory.toml` (`--since-from-config`); `GATE_COMMIT_BASE` overrides the base (CI).
- Cache (opt-in): a project step with `cache_paths = [...]` reuses an earlier PASS keyed on
  its command, the declared paths' git trees and their `.env*` digest, only in a clean
  primary checkout; built-ins are never cached; `GATE_NO_CACHE=1` disables it (run so
  after toolchain or dependency changes). Keep `.gate_cache/` gitignored.
- Evidence: each run writes `summary.txt` (revision line, one row per step,
  `# verdict:`, `# evidence: yes|no (reasons)`, `# corrective: yes|no (reasons)`). The
  checkout is re-read after the last step. `# evidence: yes` only for an unfiltered,
  unforced, unskipped GREEN run in a clean primary checkout whose tree did not change
  during the run. `# corrective: yes` only for a GREEN, unforced `--only` rerun under the
  same checkout conditions. A linked worktree, a dirty or changed tree, `--fast`, `--skip`
  or a non-GREEN run is neither. When a run is needed is the
  workflow's [close sequence](docs/process/sprint_workflow_reference.md#close-sequence).

<!-- factory:end readme -->
