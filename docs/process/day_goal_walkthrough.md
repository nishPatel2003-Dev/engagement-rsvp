# Day-Goal Walkthrough Contract

> **Owns:** the contract for mode, tip, servers, driver, waiting, assertions and evidence of the day-goal check; the [templates](sprint_workflow_templates.md#daily-plan-additions) carry outcome, starting state, identifiers and interactions inline.
> **Read when:** writing or running that check, or reading the close's day-goal record. The templates also own the field list and the day-close consequences.

Every plan with an observable runtime goal runs this walkthrough; a page load, a mocked
response, the gate's fixed e2e steps and an HTTP-only smoke are never one. A day
without such a goal names its direct evidence (CLI or query output; an artifact
walkthrough with required sections, resolving links, budget and approval evidence) and
records no walkthrough pass. Every listed field is filled at planning; a placeholder or TBD is
not a plan.

## Preconditions

Before step 1, record: primary checkout (never a worktree), the merged, synced day branch tip, clean tree, at
the planned tip; the service health route, its data routes and the user-facing route or entry point responding; every
server started after that tip's newest commit (`git log -1 --format=%cd` vs process start),
else their owner restarts them (agent in (b), user in (a)); a live-service journey passes
the [Standing Rule 2](sprint_workflow.md#standing-rules) auth check with any token
suppressed; the driver connected, else blocked.

## Server modes

Pick one per walk; never mix them.

**(a) User-run:** the user starts the servers named in the plan's `Servers:` field (the
README's run commands — defaults, or the plan's) from the primary checkout and reports them
up; the agent verifies and never starts, restarts or stops them. Their stderr must reach
the plan's named file, else that assertion is unverified unless the user pastes it.

**(b) Self-contained:** one script starts, verifies, runs and tears down in ONE tool call
with port and orphan checks ([server ops](../../AGENTS.md#implementation-boundaries)).
The day-goal walk uses the declared driver (below); a gate step proves a
regression case, never the day goal.

## Driver

The driver is declared once per project (bootstrap fills the slot below) and named in
each plan's `Driver:` field; it is one of:

- **e2e/smoke command:** the project's declared e2e or smoke command (a `[[gate.steps]]`
  entry or unit command), run against the live servers; its output is the evidence.
- **Playwright accessibility snapshots:** only when the project has a browser UI. The
  agent walks the plan's outcome interactively through Playwright MCP; enabling it is
  the user's act. Evidence is snapshot refs and DOM text.
- **Manual checklist:** a contributor performs the plan's ordered interactions and
  reports actual text per assertion; the agent records it verbatim.

Unconnected or unavailable, the walk is blocked — ask, never substitute. There is no
per-day script authoring, review or repair loop: do not write a scratch driver. A
behaviour that must be guarded after the day becomes a regression case in the plan's
Regression Coverage table. Never take an OS-level screenshot, and a screenshot never
proves a pass ([security](security_and_compliance.md)).

<!-- factory:slot walkthrough-driver -->
Automated: Playwright, `npx playwright test` against local (phone 360×740 and desktop,
EN/GU, reduced motion on and off). Interactive walks: Playwright MCP accessibility
snapshots (user enables it in /mcps). Fallback: a manual checklist on a real phone.
<!-- /factory:slot -->

## Time budget

The day-goal check totals **10–15 minutes**: the walk and its evidence fit inside it. A
failure takes the matching [Close exceptions](sprint_workflow_reference.md#close-exceptions)
row — never an hours-long driver loop at close.

## Waiting

Ready-state waits ≤30 s; a page/render wait names the facility's budget; a slow
backend scope (for example an LLM or batch call) names its owner timeout constant in
code. A poll stops on ANY terminal marker the plan names — success content or
honest-unavailable text, never one alone. Timestamp each call; report its elapsed. An
"unavailable" terminal with an honest reason is that outcome, never ok; no terminal in
the wait is a FAIL.

## Assertions and records

Record per assertion expected, actual (short verbatim snapshot text), pass/fail, elapsed
and anything unverified. Mask every identifier in the project's sensitive data classes
(`[security]` in `factory.toml`) as `<ID>` or its last four characters. A "no errors in
the log" assertion greps the named log for the named patterns and reports the count;
absent evidence never passes. Put each assertion at the cheapest tier that can prove it
(next section). Record the result against the plan's
[Day-Objective Manual Check](sprint_workflow_reference.md#day-objective-manual-check)
outcome in the log's [Day <DD> outcome entry](sprint_workflow_templates.md#sprint-log-entries),
binding the exact planned outcome to expected vs actual; the gate evidence stays a
separate field.

## Where an assertion belongs

Cheapest tier first:

1. **Offline, in the gate's `--fast` tier** — anything that needs neither a browser nor
   live data: API response shape, fixed keys, vocabulary, serialization and computed
   consistency. Put it in the owning unit's offline tests.
2. **Live API step** — only a fact about live served data that no fixture can prove.
3. **Walk step** (browser, CLI or manual) — only what a user sees or does.

An API-only assertion from the walk is recorded as an offline test case in the day's
Regression Coverage rows, not as a walk step, unless it needs live data.

## Defects and blocks

A pre-gate defect takes the
[Close exceptions](sprint_workflow_reference.md#close-exceptions) row "Walkthrough finds a
defect": fix RED→GREEN with a focused case, affected suites, re-walk the failed steps; a
failure in the driver alone takes the "Walkthrough fails in the driver" row. A block
(driver unconnected, servers stale, auth missing, access denied) records `not run` with
its reason; the day stays unverified/blocked. Ask, never work around it. Close the
browser session if any, leave user-run servers as found; the sprint-closure sweep clears
`.playwright-mcp/`.
