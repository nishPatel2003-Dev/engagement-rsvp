# Day plan requirements

Linked from planning step 4. Every `dayDD_plan.md` carries:

- A Day-Objective Manual Check per the [walkthrough contract](../../../../docs/process/day_goal_walkthrough.md#day-goal-walkthrough-contract) (the driver that contract names; explicit `Journeys:`).
- Regression Coverage rows (behavior→risk→fixture→assertion→gate step; a missing case becomes a task).
- All Standing Rules in Global Constraints: the Sprint Team; data and cloud safety with its auth check; explicit deferral; task checkboxes ticked in the task's own commit.
- Standing Rule 3 as its own bullet naming both exits: a ledgered `Ruling:` with evidence the finding is wrong, or a fix the executor may not make, becoming a P1 backlog B-ID before task close.
- The review-findings header line under the sub-skill line.
- The full Close checklist: review-findings sweep, tick/body verification, day-leftover sweep ([templates](../../../../docs/process/sprint_workflow_templates.md); [Daily Close](../../../../docs/process/sprint_workflow.md#daily-close-and-replanning); [remote handoff](../../../../docs/process/sprint_workflow.md#execution-and-integration)).
- `Journeys:` per the walkthrough contract: intersect the plan's changed routes or entry points with the registered journeys, include every exact match plus the new ids the walk records; `none — <reason>` only when no goal is observable.

## Data and cloud

Read-only data and cloud discovery (metadata, dry runs, read queries) needs no
permission in planning or execution. Check CLI/credential auth per Standing Rule 2;
if missing/expired, ask the human to log in and wait. Writes, destructive
operations, destinations and publication need separate explicit approval, not plan
approval. Tasks touching data or cloud name the applicable
[security gates](../../../../docs/process/security_and_compliance.md) and unverified work.
