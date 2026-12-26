# Intake plan template

One plan per intake, presented in chat (never saved as a file). Revision IDs follow
[Approval Identity](../../../../docs/process/sprint_workflow_templates.md#approval-identity):
the first is `intake plan r1`; any strike or change makes the next revision, never reused.

```text
intake plan r1 — source tag: intake YYYY-MM-DD: <label>
Verified approver: <handle> (<lead|approver>, from `factory intake whoami`)
Active sprint: <sprintNN, Active> | none / Draft: considered at next sprint kickoff

1. <kind> — "<quote, at most 25 words, roles only, [redacted: <class>]>"
   → <destination: owner doc slot / skill hand-off>
   Proposed: <exact text or hand-off wording>
   Sprint impact: <none | touches B-ID / blocks Day Goal / direction / capacity>
   Options: A Absorb | B Swap scope | C Replan sprint | D Stop the line (safety only)
2. ...

Not routed:
- "<quote>" — reason: <why>; suggested owner: <doc or skill>; decide: route (where) / Unresolved B-ID / drop

Skipped (secret, never quoted): <count and location in the input, if any>

Approve with: "Approve intake plan r1", "Approve intake plan r1 without 3 and 7",
"Change item 4: …", or "Approve intake plan r1, item 4 option B".
```

After approval: write only the approved items, append the approval to the active sprint
log (date, `intake plan rN`, approver role, items written, items handed off, options
chosen), run doc_check, then propose the `intake:` commit with
`Intake-approved-by: <handle>`.
