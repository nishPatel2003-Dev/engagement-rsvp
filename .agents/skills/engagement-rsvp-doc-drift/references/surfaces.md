# Doc-drift surfaces

> **Owns:** the surface table that scopes a doc-drift run, its derivation, and the self-drift rules that keep the skill and `doc_check` in step with the corpus.
> **Read when:** starting any run, to decide what is In and Out.

## Surfaces and self-drift

Derive the surface table each run; never reuse a remembered list. State it
with the run's mode, each row In or Out with a reason.

| Source | Command or file | Rows |
|---|---|---|
| Units | `[[units]]` in `factory.toml` | one per unit: its README/AGENTS.md, tests dir |
| Top level | `git ls-files` first path segments | every tracked dir with docs or deploy config |
| Index | `AGENTS.md` `## Index` bullets | each indexed dir/doc |
| Skills | `.agents/skills/*/SKILL.md` | one per skill; `.opencode/skill/*/SKILL.md` + `.opencode/agent/*.md` are second-class surfaces (identity via `skills.py` dot-base, sizes via `budgets.py`) |
| Workflows | `.github/workflows/engagement-rsvp-*.yml` | gate and commit-body workflows are Contract evidence |

Inventory In rows in bounded groups, owner first. A corpus-wide pass always
includes skills and instructions, navigation and context, plus the contract,
generated-file and stray-file rules.

Self-drift findings, repaired in the same change set:

- A unit/dir from the first two sources missing from the Index (its own bullet,
  or a row in the README Layout table that an Index bullet links), from this
  skill's scope or description wording, or from `doc_files()` in
  `scripts/doc_tools/budgets.py` (compare with the files `doc_check` reports).
- A skill/doc type with no check that covers it, or a path this skill or its
  references name that no longer exists (resolve each backticked path).
- A command this skill cites that differs from its owner README/script.

The table's reason column is what makes the run auditable: a surface that is
Out says why, and a surface this skill or `doc_check` does not name is itself a
self-drift finding.
