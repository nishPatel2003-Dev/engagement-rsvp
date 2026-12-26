# R3 — factory.toml template

Fill every value from the approved answers; drop tables the user did not use
(`[[units]]`, `[security]`). Show the whole file, labelled `factory.toml r1`.

```toml
[project]
slug = "my-app"
name = "My App"
description = "A short one-line description of the app."

[team]
sprint_days = 5
default_hours_per_day = 6

[[team.contributors]]
name = "Jane Doe"
github = "jdoe"
role = "lead"

[[team.contributors]]
name = "Raj Patel"
github = "rpatel"
role = "developer"
hours_per_day = 4

[models]  # use any model IDs `opencode models` lists
researcher = "github-copilot/claude-haiku-5.5"
general = "github-copilot/claude-haiku-5.5"
coder_lite = "github-copilot/claude-haiku-5.5"
reviewer_lite = "github-copilot/claude-sonnet-5.5"
coder = "github-copilot/claude-sonnet-5.5"
reviewer = "github-copilot/claude-sonnet-5.5"
coder_strong = "github-copilot/claude-opus-5.5"
reviewer_strong = "github-copilot/claude-opus-5.5"

[[units]]
name = "backend"
path = "backend/"
test = "uv run pytest backend/tests -q"
lint = "uv run ruff check backend"

[modules]
enabled = ["data-safety"]

[security]
sensitive_data_classes = ["customer PII", "VINs"]

[superpowers]
mode = "vendor"
```

## Validate

```bash
mkdir -p "${TMPDIR:-/tmp}/factory-setup"
# write the approved revision to "${TMPDIR:-/tmp}/factory-setup/factory.toml"
uvx --refresh --from git+https://github.com/nishPatel2003-Dev/software-factory factory check --config "${TMPDIR:-/tmp}/factory-setup/factory.toml"
```

`OK <path>` passes. A `FAIL <path>: <message>` names the field (for example
`project.slug 'My_App' must be kebab-case` or
`team.contributors[0].role must be one of developer, lead, reviewer, approver`):
fix it, show the next revision (`r2`) and get its approval before running init.
Init writes its own `factory.toml` into the repo; the temp copy is not committed.
