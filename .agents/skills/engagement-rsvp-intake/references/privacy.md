# Intake privacy rules

Owner of the wider rules: [security and compliance](../../../../docs/process/security_and_compliance.md).

- **No raw transcripts, ever.** Pasted text stays in the session. A file path is read in
  place: never copied, never saved under `docs/intake/`, never referenced by path in
  committed text.
- **Only routed results are written**, each with an evidence quote of at most 25 words and
  the source tag `intake YYYY-MM-DD: <label>` (label chosen by the user; no paths or links).
- **People by role or team only**, everywhere, including the sprint log and commit body
  ("the data lead", "the platform team"), never names or handles. The one exception is the
  `Intake-approved-by` trailer (the single named exception), which carries the verified approver's handle.
- **Sensitive data classes**: read `[security] sensitive_data_classes` from `factory.toml`
  at intake time (never from a copy); each match is replaced by `[redacted: <class>]` in
  quotes and proposed text.
- **Secrets are never quoted.** A passage holding a credential, token, key or password is
  flagged to the user ("item skipped: contains a secret") and nothing is routed from it.
- **Before proposing the commit** run `python3 scripts/doc_check.py`; it includes the
  secrets scan. Fix every finding first.

## Who may run intake

Only contributors whose role is `lead` or `approver` in `factory.toml`
`[[team.contributors]]`. Enforcement:

1. `factory intake whoami` resolves the handle from `gh api user`, then
   `git config github.user`, then the `FACTORY_USER` environment variable, never
   prompting; exit 0 only for a lead or approver. The skill stops on any other exit.
2. Only the verified handle's approval of `intake plan rN` counts; the plan records it.
3. The commit subject starts with `intake:` and carries `Intake-approved-by: <handle>`;
   `scripts/check_commit_bodies.py` (pre-push hook, gate, CI) FAILs an intake commit whose
   trailer is missing or names someone who is not a lead or approver in `factory.toml` as
   of the commit's parent.

These checks prevent accidental use by non-leads; they are not authentication (handles can be self-asserted), so repo access and PR review remain the control.
