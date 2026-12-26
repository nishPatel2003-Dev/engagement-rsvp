---
name: engagement-rsvp-intake
description: "Use when new information reaches the engagement-rsvp project as pasted text or a file (meeting transcript, notes, email, decision): a lead or approver routes each item to its owner doc or skill through one approved intake plan, checking active-sprint impact; no raw transcripts are stored."
---

# engagement-rsvp Intake

Trigger: "Run the engagement-rsvp-intake skill: <pasted text | file path>". Inputs are
pasted text and file paths only. A link, wiki, Teams or Confluence page: decline and ask
for the text pasted or saved as a file. Detail:
[routing](references/routing.md), [privacy](references/privacy.md),
[plan template](references/intake-plan-template.md).

## Steps

0. **Verify the role.** Run `factory intake whoami`. Non-zero exit: quote its message and
   stop; only a `lead` or `approver` in `factory.toml` may run intake or approve its plan.
   Only that verified handle's approval counts; record it in the plan.
1. **Extract items.** Read pasted text in session; read a file in place (never copy it).
   Per item: kind, an evidence quote of at most 25 words, people by role or team only,
   sensitive data redacted per [privacy](references/privacy.md). A secret is never quoted:
   flag the passage and route nothing from it.
2. **Route each item** to its owner per [routing](references/routing.md): vision slots,
   backlog (delegated to the
   [engagement-rsvp-backlog-items skill](../engagement-rsvp-backlog-items/SKILL.md)),
   brief blockers, sprint-log decisions, owner-doc slots, a P1 B-ID for security, team
   changes delegated to the
   [engagement-rsvp-team-change skill](../engagement-rsvp-team-change/SKILL.md).
   Unroutable items go to a "Not routed" list (quote, reason, suggested owner); the user
   decides each (route where / Unresolved B-ID / drop) before anything is written.
3. **Check active-sprint impact.** An item affects the sprint if it touches a pulled B-ID,
   blocks a Day Goal or today's task, changes sprint-goal direction, or changes capacity
   (team-change skill). Per flagged item offer A Absorb (always) plus at least one of
   B Swap scope, C Replan sprint, D Stop the line (D only for a correctness, security or
   data-safety risk to in-flight work). Chosen options take effect from the next morning
   planning; today's plan continues unless D. No active sprint or a Draft brief: no
   check; the plan notes "considered at next sprint kickoff".
4. **Present ONE plan**, `intake plan r1`, per the
   [plan template](references/intake-plan-template.md): numbered items with kind, quote,
   destination, proposed text and sprint option. The user approves it whole or by number
   ("Approve intake plan r1 without 3 and 7", "Change item 4: …", "item 4 option B");
   any change makes `intake plan r2` per
   [Approval Identity](../../../docs/process/sprint_workflow_templates.md#approval-identity).
   Never write or replan before approval.
5. **Write only approved items.** Intake itself edits only vision slots, the active
   brief's `Current blockers`, the active sprint log (dated decision entries) and
   owner-doc slots, never framework text, day designs or plans, the Day Goal Map or pulls.
   Delegated items go to their skill with the approved wording and the source tag
   `intake YYYY-MM-DD: <label>`; that skill asks for its own approvals.
6. **Log.** Append the approval to the active sprint log: date, `intake plan rN`, approver
   role (roles only), items written, items handed off, options chosen. No active sprint:
   put the same in the commit body only.
7. **Verify.** Run `python3 scripts/doc_check.py` (includes the secrets scan) and fix every
   finding.
8. **Propose the commit** (never commit without the user's go): subject `intake: <label>`,
   Provenance / Rulings / Evidence per the
   [commit schema](../../../docs/process/sprint_workflow_templates.md#commits),
   and the trailer `Intake-approved-by: <handle>` (the verified lead or approver).
   `scripts/check_commit_bodies.py` FAILs an intake commit without it.

## Never

- Store a raw transcript: nothing under `docs/intake/`, no copied file, no source path or
  link in committed text.
- Name people (the `Intake-approved-by` handle is the only exception), quote over 25 words, quote a secret or an unredacted sensitive class.
- Edit day designs or plans, pulls or capacity: hand off to the planning, backlog or
  team-change skill.
