# engagement-rsvp architecture

> **Owns:** the system structure — repository layout, code units and their boundaries, runtime components and data flow.
> **Read when:** adding or moving code, choosing where a change belongs, or checking a unit's dependencies.

## Overview

<!-- factory:slot architecture-overview -->TODO(bootstrap): describe the system in a few paragraphs — components, how they interact, main data flow. Current state only.<!-- /factory:slot -->

## Layout

Documentation paths follow `factory.toml` `[layout]`: docs `docs/`, process `docs/process/`, backlog `docs/process/backlog.md`, in-flight specs `docs/superpowers/`, archive `archive/`, skills `.agents/skills/`.

No code units are declared yet; add `[[units]]` entries to `factory.toml`.

<!-- factory:slot architecture-layout -->TODO(bootstrap): describe the repository layout beyond the units above — top-level directories, ownership boundaries and what each contains.<!-- /factory:slot -->

## Boundaries and dependencies

<!-- factory:slot architecture-boundaries -->TODO(bootstrap): state which units may depend on which, public interfaces between them, and what must never cross a boundary.<!-- /factory:slot -->

## Decisions

<!-- factory:slot architecture-decisions -->TODO(bootstrap): record the standing architectural decisions (one line each: decision, reason, owner). Superseded ones are deleted; history lives in git.<!-- /factory:slot -->
