# Superpowers lookup

Owned by the parallel-plan-execution skill. Finds the installed
`superpowers:subagent-driven-development` skill's `scripts/` directory.
Entries of `harness.superpowers_paths` may be globs, `~` or repo-relative
(run from the main repo root); an entry is either the Superpowers root
(`<p>/skills/...`) or itself a skills directory (`<p>/...`). Same logic as
`factory doctor`. With `[superpowers] mode = "vendor"` the vendored copy in
`.agents/skills` (pinned `v7.1.0`) is searched first.

## Bash lookup

```bash
SDD=""
for p in '.agents/skills' '~/.config/opencode/node_modules/superpowers' '~/.config/opencode/superpowers' '~/.agents/superpowers' '~/.agents/skills' '~/.claude/plugins/*/superpowers*' '~/.claude/skills' '~/.copilot/skills' '.github/skills' '.agents/skills'; do
  p="${p/#\~/$HOME}"
  while IFS= read -r m; do
    for d in "$m/skills/subagent-driven-development/scripts" "$m/subagent-driven-development/scripts"; do
      [ -z "$SDD" ] && [ -d "$d" ] && SDD="$(cd "$d" && pwd)"
    done
  done < <(compgen -G "$p" | sort)
  [ -n "$SDD" ] && break
done
if [ -z "$SDD" ]; then
  echo "Superpowers not found at .agents/skills, ~/.config/opencode/node_modules/superpowers, ~/.config/opencode/superpowers, ~/.agents/superpowers, ~/.agents/skills, ~/.claude/plugins/*/superpowers*, ~/.claude/skills, ~/.copilot/skills, .github/skills, .agents/skills; run \`factory doctor\`" >&2
fi
```

If the message prints, stop and report it; do not continue the plan.
