# Bootstrap recon checklist

Dispatch to `researcher`. Read-only: no installs that change lockfiles, no
builds that deploy, no cloud or data queries, no credential, cookie, token or
`.env` reads (list such files by path only). Report each item with evidence
(file path + line, or command + real output) or `not found`; never guess.

1. **Languages and toolchains:** manifests (`pyproject.toml`, `package.json`,
   `go.mod`, `Cargo.toml`, `pom.xml`…), lockfiles, version pins.
2. **Layout:** top-level directories and what each holds; candidate code units
   (name, path) with their own manifests or test trees.
3. **Commands per unit:** test, lint, typecheck, build — from manifests, Makefiles,
   task runners, CI. Mark which were run (offline only) and their result; a skip
   is not a pass.
4. **Existing docs:** READMEs, ADRs, wikis-in-repo, CONTRIBUTING, agent guidance;
   facts that belong in vision, architecture or operations.
5. **CI:** workflow files, the steps they run, required checks.
6. **Data stores:** databases, warehouses, buckets, files referenced in config
   or code; access mode; any sensitive data class suggested by names or schemas.
7. **Deployment:** targets, scripts, IaC, environments named in config.
8. **Hazards:** tracked files matching secret patterns or likely-forbidden paths
   (report path only, never contents).

## From evidence to proposed `factory.toml` edits

- `[[units]]`: one per independently tested unit — `name`, `path`, `test`,
  optional `lint`, using commands recon proved.
- `[gate.steps]`: unit tests/lint/typecheck that CI or the team treats as
  required; `fast = true` for steps that run in seconds.
- `[security]`: `sensitive_data_classes` from item 6, `forbidden_paths` from
  item 8 plus `.env`/key patterns, `approval_required` for every live action
  found in items 6-7.
- `[modules]`: `data-safety` if data stores hold sensitive classes;
  `frontend-design-system` if a UI unit exists; `cloud-deploy` if cloud
  deployment exists. Data stores present but `data-safety` declined → B-ID.
- `[layout]`: keep defaults unless existing docs, process or backlog paths
  conflict; propose only the keys that must move.

Present the edits as a diff with the evidence line for each; unproven commands
stay out and become open-question B-IDs.
