# Sprint 01 brief — <sprint title>

> **Owns:** the Sprint 01 brief — scope, goal, capacity, candidate order and current blockers.
> **Read when:** executing Sprint 01 or planning its days.
> **Status:** Draft — awaiting team planning.
> **Workflow:** [Shared sprint workflow](../../docs/process/sprint_workflow.md).

This brief is a guided skeleton. The team fills it at the Sprint 01 kickoff
([kickoff prompt](../../docs/process/sprint_workflow_templates.md#opencode-sprint-kickoff));
the agent proposes, the user approves. Until then the status stays Draft and
unfilled sections are INFO only. On approval set the status to the current
revision line (e.g. `Approved <date>; Brief R1`). Delete these guidance lines
and the examples once a section is filled; history goes to the sprint log.

## Sprint Goal

Sprint goal: <one sentence: the outcome a stakeholder can observe at sprint end>
Journey: <vision [delivery-horizon](../../docs/vision/vision.md#delivery-horizons) row this advances; what is deliberately left for later>
Done when:
- <observable condition, naming who verifies it and how (tests, walkthrough, evidence)>
- <the recorded close evidence: walkthrough, `doc_check` pass and the actual day-close gate verdict; skipped legs never count as green>
Dependencies: <see the Day Goal Map for handoffs and conditional work>
Current blockers: <unresolved facts or decisions with owner links; no history>

> Example: *Sprint goal: a user can export their report as CSV from the dashboard. Done when: Jane verifies export with tests on the integrated view; the product owner records the ready revision.*

## Sprint Team

Capacity owner ([Standing Rule 1](../../docs/process/sprint_workflow.md#standing-rules)). At kickoff, pick the
people taking part from the contributor pool listed in `factory.toml`
(`[[team.contributors]]`) and enter their hours for each day (0 = off). The block is not
re-asked each morning; a mid-sprint change is a material change handled with options
and a user choice.

| Contributor | GitHub | Role | Day 1 | Day 2 | Day 3 | Day 4 | Day 5 |
|---|---|---|---|---|---|---|---|

<!-- Example row (copy under the header above, one per participant):
| Jane Doe | jdoe | developer | 6 | 6 | 6 | 6 | 6 |
-->

## Sprint Design

Capacity: <summarise the Sprint Team block, e.g. "Jane Mon-Thu, Sam Mon-Wed; N person-days">
Constraints: <data, security, environment or dependency limits that bound the sprint; link owners>
Design revision: <R1>; approval evidence: <sprint-log entry link or Pending>

Proposed candidates, not pulls (order by value for the sprint goal):

| # | Candidate | B-IDs | Why now |
|---|---|---|---|
<!-- | 1 | <candidate> | B-NNN | <reason it comes first> | -->

In-flight specs and plans for this sprint live under [docs/superpowers](../../docs/superpowers/README.md).

Revision (R1, <date>): <what changed and why>; approved by <name>
Addition (R2, <day> planning): <B-IDs pulled and why>; see the day plan.

Pulled B-IDs: <none yet — B-IDs are pulled only after daily-plan approval and recorded here with their backlog Status `Pulled` and Pulled into `sprint01`>
Carried to a later sprint: <B-IDs deliberately left out>

## Day Goal Map

One row per planned day; this table is authoritative for day goals. Daily designs link here and do not copy it.

| Day | Outcome Goal | Dependencies / Constraints |
|---|---|---|
| 1 | <goal for the day; assignee by name, within that day's Sprint Team hours> | <handoffs, conditional work, immovable items> |
| 2 | <goal for the day; assignee by name, within that day's Sprint Team hours> | <handoffs, conditional work, immovable items> |
| 3 | <goal for the day; assignee by name, within that day's Sprint Team hours> | <handoffs, conditional work, immovable items> |
| 4 | <goal for the day; assignee by name, within that day's Sprint Team hours> | <handoffs, conditional work, immovable items> |
| 5 | <goal for the day; assignee by name, within that day's Sprint Team hours> | <handoffs, conditional work, immovable items> |

## Daily File Map

Planning index, not a code inventory. One row per day as its design and plan are created
under `docs/sprint01/days/`.

| Day | Design | Plan | Outcome / notes |
|---|---|---|---|
<!-- | 01 | design link | plan link | Closed <date>; outcome in the sprint log | -->

Daily files follow the [Day Card skeleton](days/README.md).

## Stakeholder input log

| Received | Input | Disposition |
|---|---|---|
<!-- | <date> | <what a stakeholder asked or ruled> | <B-ID, note, or Open — what is awaited> | -->
