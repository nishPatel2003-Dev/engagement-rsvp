# R5 — Commit and handover

## Commit proposal

Show `git status --short` and the full message; commit only after the user approves
that exact message ("Approve commit"). Never push. Use the factory commit schema:

```text
chore: install agentic factory <version> (<slug>)

Provenance: agentic-factory-setup session; factory.toml <revision> approved by <user>;
factory init --no-input <flags used>; context docs: <paths or none>.
Rulings: <e.g. --adopt kept README.md, AGENTS.md (merge after bootstrap); Superpowers vendored; or none>
Evidence: factory check OK; init exit <code>; doc_check <N FAIL, N WARN, N legacy>;
factory doctor <GREEN count> GREEN, non-GREEN: <each line, expected or fixed>.
```

`git add -A` is acceptable only when preflight showed a clean tree; otherwise add the
paths init reported. If the pre-push hook is installed, it runs on push, not commit.

## Handover

Tell the user, then stop:

> Setup is done. Open a **new** OpenCode session in this repo (so the new skills and
> seats load) and paste:
>
> ```text
> Run the <slug>-bootstrap skill for this repo. Read the docs in docs/intake/ and the
> legacy baseline first, recon the repo, then interview me one section at a time.
> Show each section as a draft with a revision ID; I approve each one explicitly,
> e.g. "Approve vision r1". Do not plan Sprint 01.
> ```

Replace `<slug>` with the approved slug (e.g. `my-app-bootstrap`). After the
bootstrap, the team runs `factory doctor` and starts Sprint 01 with the kickoff prompt in
`docs/process/sprint_workflow_templates.md`. You do not run the bootstrap or plan a sprint.
