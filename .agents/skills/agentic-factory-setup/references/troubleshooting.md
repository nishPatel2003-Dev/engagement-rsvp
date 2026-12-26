# R4 — Troubleshooting

`FACTORY` = `uvx --refresh --from git+https://github.com/nishPatel2003-Dev/software-factory factory`.
Quote the real line; classify it; fix only with the user's agreement.

## Expected (explain, no action)

| Output | Meaning |
|---|---|
| `Installed N files into . (manifest: .factory/manifest.json)` | success |
| `N pre-existing files recorded as legacy (INFO)` | existing docs and code: they report INFO, not FAIL; migrate later with `<slug>-doc-drift` |
| `Kept N existing file(s) ... kept: <path>` | `--adopt` kept them; merge `AGENTS.md`/`README.md` by hand after bootstrap |
| `Appended the factory pointer block to the adopted .github/copilot-instructions.md` | Copilot now routes to `AGENTS.md` |
| `Superpowers vX vendored into .agents/skills (N skills)` | vendor mode worked |
| doc_check INFO for `TODO(bootstrap)` / doctor `WARN slots N unfilled bootstrap slots` | normal until the bootstrap fills them |
| doctor `WARN hook core.hooksPath is unset` | hook not chosen; offer `git config core.hooksPath` from the message |
| doctor `INFO legacy`, `INFO superpowers-latest` (offline) | informational |

## Problems

| Output | Cause | Fix |
|---|---|---|
| `FAIL refusing to overwrite existing files (use --force, or --adopt to keep them)` | files the factory ships already exist | re-run with `--adopt` (keeps them); `--force` only if the user explicitly asks |
| `FAIL --no-input ... pass --install-hook ...` | a hook decision was needed | ask the user; add `--install-hook` (`--replace-hook` only with their consent) |
| `FAIL --no-input needs --config FILE` | config path missing | pass the validated temp `factory.toml` |
| `FAIL ... project.slug ... must be kebab-case` / `role must be one of` / `github ... is duplicated` / `models.<seat> must be pinned` | invalid config | fix the field, new revision, re-approve, `FACTORY check --config` |
| `FAIL config file not found` / `is not valid TOML` | temp path or quoting | re-write the approved file; re-check |
| `FAIL ... resolve outside --dest` | symlink or `..` in a path | remove the symlink or fix the `[layout]` / `--context` path |
| `FAIL doc_check ... remove the secret from <path>` | a secret-looking value in an installed or adopted file | the user removes it (never print it), then `python scripts/doc_check.py` |
| `FAIL doc_check reported failures ... in N file(s)` on pre-existing docs or code | files not recorded as legacy | `FACTORY legacy scan --dest .` to list, then `FACTORY legacy scan --write --dest .` with approval; re-run `python scripts/doc_check.py` |
| `legacy scan`: `... scripts are older than this CLI — run \`factory refresh\` first` / `doc_check.py crashed (...)` / doc_check `unrecognized arguments: --json` | an existing install with scripts from an older factory | `FACTORY refresh --dry-run --dest .` to preview, then `FACTORY refresh --dest .` with approval; edited scripts are listed (exit 2) with `<file>.factory-new` beside each: the user merges (`diff -u <file> <file>.factory-new`) and deletes the copy, then re-run refresh and `legacy scan` |
| `WARN Superpowers vX not vendored: ...` / doctor `FAIL superpowers not vendored` | download failed (network, proxy, rate limit) | fix the network, then `FACTORY superpowers sync --dest .` |
| doctor `FAIL copilot ... does not point to AGENTS.md` | kept copilot file lacks the pointer | `FACTORY legacy scan --write --dest .` (repairs the pointer) |
| doctor `FAIL seat <seat> ...` | seat file and `factory.toml` pin disagree | fix the pin in `factory.toml` and the `model:` line in `.opencode/agent/<seat>.md` together |
| doctor `WARN version installed X != factory Y` / `WARN drift ...` | scripts from an older factory or edited framework files | `FACTORY refresh --dry-run --dest .`, then `FACTORY refresh --dest .` with approval; files it lists as edited are merged from their `<file>.factory-new` copy, which is then deleted (see the factory README "Manifest and upgrades") |
| doctor `FAIL bash ...` | bash missing (Windows) | install Git for Windows or set `FACTORY_BASH` |
| `uvx` cannot reach github.com | VPN / proxy / sign-in | the user fixes access; never use their tokens |

After any fix, re-run `python scripts/doc_check.py` and `FACTORY doctor --dest .`, and
explain each remaining non-GREEN line.
