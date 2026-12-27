# Security and Compliance

> **Owns:** the always-on security, data-handling and live-action rules for people and agents in this repo, and the meaning of `[security]` in `factory.toml`.
> **Read when:** touching credentials, sensitive data, cloud or MCP writes, servers, commits that could carry data, or when auth fails.

These rules are framework: they bind every session, seat and skill, and no plan
approval relaxes them. Approval to act is an explicit user decision for that action
([Standing Rule 2](sprint_workflow.md#standing-rules)).

## Repository contents

- Never commit credentials, keys, tokens, private or personal data, or real data
  exports. Generated outputs stay gitignored.
- Forbidden tracked paths (`[security].forbidden_paths`):
  `.env`, `*.pem`, `web/.env*`, `supabase/.env*`.
- Sensitive data classes (`[security].sensitive_data_classes`):
  guest PII, credentials.
  They never appear in commits, logs, docs, prompts, test fixtures or evidence; mask
  identifiers in evidence ([walkthrough](day_goal_walkthrough.md#assertions-and-records)).
- `scripts/doc_tools/secrets.py` scans tracked files for secret patterns and forbidden
  paths; it runs in `scripts/doc_check.py` and as the gate's `secrets` step. A finding
  blocks the commit or push; a false positive is fixed in the scanner config with a
  ledgered `Ruling:`, never by weakening the pattern silently.

## Approvals for live actions

- Explicit user approval first (`[security].approval_required`):
  cloud writes, publication, destructive data ops, production database writes, migrations to production;
  always also: cloud or data writes, DDL, destination changes, publication,
  deployment, merges, force-pushes, deletes, public comments, bulk edits and messages
  sent on someone else's behalf.
- MCP writes (issue trackers, wikis, code hosts, chat) are live production actions:
  confirm scope and exact content with the user before writing.
- Investigate read-only first in an unfamiliar system.
- Plan approval, a generated `Approved` field or a previous approval is not approval
  for a live action.

## Credentials and authentication

- Never read, copy or reuse browser cookies, tokens or credential-store files to
  bypass a login. When authentication is required, ask the user to log in manually and
  wait.
- Never log, echo or paste a secret; suppress tokens in command output and evidence.
- Report auth or tooling failures transparently; never work around them silently.
- Superpowers: set `SUPERPOWERS_DISABLE_TELEMETRY=1` to opt out of its telemetry; vendored
  Superpowers code (`factory superpowers sync`) is reviewed in the sync's pull request.
- Never take an OS-level screenshot; use accessibility snapshots
  ([walkthrough driver](day_goal_walkthrough.md#driver)).

## Servers

Self-contained only (start, verify and stop within one tool call with port and tree
checks), or servers the user starts and owns, which the agent verifies and never
starts, restarts or stops ([server modes](day_goal_walkthrough.md#server-modes)).
Servers bind to loopback unless the plan names otherwise with approval.

## Agent seats and handoffs

- Every seat keeps these rules; seats never touch credential stores, cookies or token
  files, and a seat's report never contains secrets or sensitive data.
- Handoff prompts ([prompt-handoff skill](../../.agents/skills/engagement-rsvp-prompt-handoff/SKILL.md)) exclude
  secrets, credentials, private data, real data samples and sensitive identifiers;
  they reference owners by path instead.
- Outgoing commits contain only approved work with no secrets or private data
  ([handoff reference](sprint_workflow_reference.md#reference-execution-worktrees-and-handoff)).

## Data access

Query and data-source policy — dry runs, cost cap, in-memory raw data, evidence log,
approval for writes — is owned by [DATA_SAFETY.md](../../DATA_SAFETY.md).

## Project rules

<!-- factory:slot security-project -->
- **Regulated data:** guest phone numbers and surnames are personal data (UK GDPR,
  India DPDP Act). Collect only what the RSVP needs; admins delete a household on
  request; all guest data is deleted within 90 days after the event.
- **Retention:** login attempts are deleted after 30 days ([supabase](../data/supabase.md)).
- **Read-only for agents:** `supabase-production`.
- **Couple photos:** only on the gated site and in the private repo; never published
  elsewhere without the couple's approval.
- **Keys:** Supabase anon key in the browser only; the service-role key never in the
  browser or the repo.
<!-- /factory:slot -->
