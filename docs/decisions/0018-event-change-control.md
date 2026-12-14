# 0018: Event and schema changes go through git: tracking plan, alias seed, model contracts

- **Status:** Proposed
- **Date:** 2026-12-14
- **Plan section:** [8. Schema and event changes](../plan.md#schema-and-event-changes); detail in [operations.md](../operations.md#2-schema-and-event-changes)

## Context

Product engineers change events constantly. A rename or removed property breaks funnels without an error. The brief asks how schema or event changes are handled. Two audiences are affected: dashboards and agents.

## Options considered

| Option | For | Against |
|---|---|---|
| **Tracking plan in git, enforced by RudderStack; renames via `event_aliases` seed; unknown events stay out of metrics until allowlisted; dbt model contracts on marts** | Changes are reviewed; history stays continuous; breakage fails in CI | Adds a pull request to every instrumentation change |
| Free-form events, fix in SQL when broken | No friction for engineers | Breakage found by users; silent drops |
| Strict block of any unplanned event | Cleanest data | Engineers route around it; events lost |

## Decision

The tracking plan is versioned in git and a change needs review. RudderStack flags violations (and blocks later, once the plan is trusted). Renames are recorded in the alias seed with an effective date. Unknown events are stored but excluded from metrics, with a daily new-event report. Marts have model contracts; metric definitions carry a version.

## Why

- Review at the source is cheapest; the daily report catches whatever skips review.
- Aliases keep a rename from creating a false drop to zero (planted and tested in the prototype).
- Contracts convert a silent downstream break into a CI failure.

## What we give up

Speed of instrumentation: a change costs a pull request. Flag-and-forward at first means some bad events reach raw; they just do not reach metrics.

## Likely challenges and our answers

- **"Engineers will bypass the tracking plan."** The unknown-event report and exclusion from metrics make bypassing visible and useless.
- **"What about a property type change?"** The plan pull request lists affected models; CI builds against the new schema; contracts fail if a mart column changes type.
- **"Backfilling after a metric change?"** Metric tables are small; rebuild in full and note the changelog date.

## If our assumptions are wrong

| Alternative assumption | Best choice then | Why |
|---|---|---|
| Hops has no tracking plan and engineers will not adopt one | Rely on the unknown-event report plus allowlist; skip enforcement | Enforcement without buy-in is bypassed |
| Instrumentation is centralised in one small team | Block unplanned events outright | Low friction, cleanest data |
| Events are generated server-side from a typed schema (for example protobuf) | Generate the tracking plan from that schema | One source of truth |
| Many teams change sources at once | Data contracts at the source with producers owning them | Review by one AE becomes a bottleneck |
