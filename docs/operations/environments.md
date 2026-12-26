# engagement-rsvp environments

> **Owns:** the environments the project runs in, how to choose between them, and the rules for runs, deploys and writes against each.
> **Read when:** running a job, deploying, choosing an environment, or doing any write outside the local tree. Approval rules: [security and compliance](../process/security_and_compliance.md).

## Environments

| Environment | Purpose | Writes allowed | Approval needed |
|---|---|---|---|
<!-- | local | development and tests | yes | no | -->

<!-- factory:slot environments-table -->TODO(bootstrap): add one row per environment (local, test, staging, production…), under the header above, with purpose, whether writes are allowed and what approval each needs.<!-- /factory:slot -->

## Choosing an environment

<!-- factory:slot environments-selection -->TODO(bootstrap): state the default environment and the rule for selecting another (flags, config, who may change it).<!-- /factory:slot -->

## Run and deploy procedures

<!-- factory:slot environments-procedures -->TODO(bootstrap): list how to run, schedule and deploy, with the checks before and evidence after. Cover only what exists today.<!-- /factory:slot -->

## Operational limits

Actions needing prior approval (from `factory.toml` `[security]`): cloud writes, publication, destructive data ops.

<!-- factory:slot environments-limits -->TODO(bootstrap): record cost, quota, schedule and single-flight limits that apply to runs.<!-- /factory:slot -->
