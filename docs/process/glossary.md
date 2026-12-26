# Glossary

> **Owns:** the meaning of the factory's terms for people and agents.
> **Read when:** a term in AGENTS.md, the process docs, a skill or a script output is unclear.

| Term | Meaning |
|---|---|
| **Factory** | This repo's agentic development setup: routing, process docs, skills, agent seats, checks and gate, installed by `factory init`. |
| **`factory.toml`** | The one config file: project, contributor pool, seat models, units, gate steps, security lists, modules, layout. |
| **AGENTS.md** | Every agent's entry point; its reading matrix says what to read per task. |
| **Bounded Context** | The rule that agents load only what an operation needs (three tiers), never whole folders or past sprints. |
| **Tier 0 / 1 / 2** | Tier 0: AGENTS.md plus today's Day Card. Tier 1: the operation's Bounded Context row. Tier 2: anything else, by anchor or B-ID only. |
| **Owner doc** | The single doc that owns a fact; everything else links to it. |
| **Owns / Read when** | The two header lines every current doc starts with. |
| **Budget** | A doc's size limit (soft WARN, hard FAIL), keeping agent reading small. |
| **Superpowers** | Required external skill pack: brainstorming, writing plans, subagent-driven development, TDD, review, worktrees. |
| **Skill** | A procedure an agent loads on demand (`.agents/skills/<slug>-*`), for example morning planning or backlog grooming. |
| **Seat** | A subagent role in `.opencode/agent/`: researcher, general, coder-lite/coder/coder-strong, reviewer-lite/reviewer/reviewer-strong. |
| **Task tier** | `lite`, `standard` or `strong` on each plan task; picks the coder and reviewer seat. |
| **Orchestrator** | The main session agent: plans, dispatches seats, reads diffs and real output, rules on findings. |
| **Ruling** | A recorded decision with evidence and its cost if wrong (ledger or commit `Rulings:` line). |
| **Fix-all** | Every review finding is fixed, Minor included; the only exits are a ruling with evidence or a P1 B-ID for a blocked fix. |
| **Unit** | A code area declared in `factory.toml` (`[[units]]`) with its test and lint commands. |
| **Sprint / day** | The sprint has N days (`team.sprint_days`); the day is the only planning unit. |
| **Contributor pool** | Everyone who may work on the project (`[[team.contributors]]`); changed with `factory team`. |
| **Sprint / day / person branch** | `sprint-NN-YYYY-MM-DD` from main, `sprint-NN-day-DD` from the sprint branch, `sprint-NN-day-DD-<handle>` from the day branch; people work only on their person branch and main changes once per sprint ([branching](branching.md)). |
| **Integration owner** | The person today's plan names to merge ready person branches and close the day (day-close skill); default the sprint's lead. |
| **Shared-file rule** | On a person branch only your code, tests and your own plan checkboxes change; brief, log, backlog and vision change at day close (`factory branch check`). |
| **Sprint Team** | The brief's table of who from the pool is in this sprint and their hours per day; it is the capacity. |
| **Intake** | The lead/approver-only skill that routes new information (pasted text or a file: transcript, notes, decision) to owner docs and skills; raw transcripts are never stored. |
| **intake plan rN** | The one numbered plan an intake presents for approval; any strike or change makes the next revision. |
| **Brief** | `docs/sprintNN/sprintNN_brief.md`: sprint goal, team, day goal map, blockers, pulls. |
| **Day Card / design / plan** | Today's goal card in the brief; `days/dayDD_design.md` and `dayDD_plan.md`, each approved before work starts. |
| **Sprint log** | Append-only record of the sprint's decisions and outcomes. |
| **Backlog** | `docs/process/backlog.md`: the only tracker. |
| **E-xx / US-xx / B-ID** | Epic, user story, backlog item. The B-ID is the only thing a sprint pulls; IDs are never reused. |
| **Pulled** | A B-ID scheduled into the active sprint after daily-plan approval. |
| **Approval** | A user's explicit yes to one exact revision of a design or plan; a generated "Approved" field is not approval. |
| **Walkthrough** | The live check that the day goal works, using the driver the walkthrough contract names. |
| **Gate** | `scripts/gate`: one command that checks nothing regressed. |
| **GREEN / RED / INCOMPLETE** | All steps passed / a step failed / something skipped or could not run. A skip is never a pass. |
| **Evidence** | A gate run that counts for closing a day: GREEN, full, unforced, primary checkout, clean tree. |
| **Corrective run** | A clean `--only` rerun after a fix, recorded as `# corrective: yes`. |
| **Commit schema** | Every commit body has `Provenance:`, `Rulings:` and `Evidence:` lines. |
| **Primary checkout / lane / worktree** | The main clone; a lane is a parallel git worktree an implementer works in. A worktree run is never evidence. |
| **Wave** | A batch of independent plan tasks run in parallel by the parallel-plan-execution skill. |
| **Bootstrap** | The guided first-setup skill that interviews the team and fills the project slots. |
| **Slot** | A marked region (`factory:slot`) in a templated doc holding project content; upgrades keep it. |
| **Module** | Optional add-on (data-safety, frontend-design-system, cloud-deploy) added with `factory module add`. |
| **Manifest** | `.factory/manifest.json`: every installed file, its class and checksum. |
| **Framework / templated / project / adopted** | File classes: factory-owned as-is; factory text with project slots; owned by the project; an existing file kept by `init --adopt`. |
| **Legacy baseline** | `scripts/doc_tools/legacy_baseline.txt`: files (docs and code) that pre-date the install; their findings are INFO (secrets excepted) until migrated with the doc-drift skill. |
| **Doctor** | `factory doctor`: health check of the installation. |
| **Archive** | `archive/`: closed sprints and delivered plans; history, not current guidance. |
| **In-flight** | `docs/superpowers/`: specs and plans for work still underway. |
