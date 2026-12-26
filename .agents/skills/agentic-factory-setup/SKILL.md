---
name: agentic-factory-setup
description: "Use when installing the agentic factory into a repo: preflight and recon the repo, agree factory.toml with the user in chat (defaults and examples), validate it, run `factory init --no-input`, explain the results, propose the install commit and hand over to the bootstrap skill."
---

# Agentic factory setup

You install the factory **with** the user, in chat. `factory init` never prompts here:
you gather every answer, the user approves a complete `factory.toml`, then you run init
with `--no-input`. You never run the bootstrap or plan a sprint.

References (beside this file):
[R1 preflight and recon](references/preflight-recon.md) ·
[R2 questions, seats, presets](references/questions.md) ·
[R3 factory.toml template](references/factory-toml.md) ·
[R4 troubleshooting](references/troubleshooting.md) ·
[R5 commit and handover](references/handover.md)

`FACTORY` below means
`uvx --refresh --from git+https://github.com/nishPatel2003-Dev/software-factory factory`.

## Hard rules

- Read-only until the user approves `factory.toml`. Never read credential stores,
  cookies, tokens or `.env` files; ask the user to log in themselves.
- Never `--force` unless the user explicitly asks for it in this session.
- Never re-init a repo that already has `factory.toml` or `.factory/manifest.json`: stop and
  offer `FACTORY doctor` (plus `refresh` for old scripts / `legacy scan --write`
  for pre-existing docs and code / `module add` / `superpowers sync`).
- Cite evidence (path, command output) for every recon claim; mark guesses `unproven`.
- Never commit without explicit approval; never push.

## Steps

1. **Preflight** (R1): repo root, clean or committed git status, bash, python3 >= 3.11,
   uv/uvx, git, reachability of github.com, no existing factory. Report a table;
   stop on any blocker with the fix.
2. **Recon** (R1): docs and `.github/copilot-instructions.md` (-> `--adopt`), build
   files and real test/lint commands per unit, UI, data stores, cloud deploy,
   docs worth seeding (-> `--context`). Show findings with evidence.
3. **Ask** (R2) in at most five grouped turns; each turn shows defaults, concrete
   examples and recon-based recommendations, and accepts "use defaults":
   1. project (name, slug, description) + contributor pool + sprint length/hours;
   2. model pins (run `opencode models`; propose a preset; explain the 8 seats);
   3. units + modules;
   4. sensitive data classes + Superpowers mode;
   5. context docs, `--adopt`, git hook (recommend yes).
   Validate each answer as it arrives (slug kebab-case, roles, numbers > 0,
   unique handles, models listed by `opencode models`) and re-ask only what failed.
4. **Approve** (R3): show the complete `factory.toml` as revision `factory.toml r1`
   and ask for "Approve factory.toml r1". Any change makes `r2` and needs new
   approval. Write it to a temp path **outside** the repo (e.g.
   `$TMPDIR/factory-setup/factory.toml`), run `FACTORY check --config <tmp>`;
   on FAIL fix, re-show as the next revision and re-approve.
5. **Init**: show the exact command, then run it and capture all output:
   `FACTORY init --config <tmp> --dest . --no-input [--adopt] [--context PATH ...] [--install-hook]`.
   A `--no-input` error names the flag that is missing: ask the user, don't guess.
6. **Interpret** (R4): classify every INFO/WARN/FAIL line as expected or a
   problem, fix problems with the user, then run `FACTORY doctor --dest .` and
   explain each non-GREEN line.
7. **Commit** (R5): propose the commit (subject + `Provenance:`/`Rulings:`/`Evidence:`)
   and the file list; commit only after the user approves that exact message.
8. **Hand over** (R5): tell the user to open a NEW session and paste the bootstrap
   prompt with their slug. Stop there.

## Red flags

| Thought | Reality |
|---|---|
| "I'll just run `factory init` and let it ask" | It cannot be answered from here; always `--no-input`. |
| "Defaults are fine, skip the approval" | Approval of the full file revision is required. |
| "Conflicts -> add --force" | Only `--adopt`, or `--force` if the user asks. |
| "Init done, I'll start the bootstrap" | The bootstrap runs in a new session the user starts. |
