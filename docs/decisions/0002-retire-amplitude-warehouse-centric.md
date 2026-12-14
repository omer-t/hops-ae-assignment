# 0002: Replace Amplitude with a warehouse-centric stack

- **Status:** Proposed
- **Date:** 2026-12-14
- **See:** [5. Alternatives](../plan.md#5-alternatives), [README: architecture](../../README.md#architecture)

## Context

The brief names three pains: Amplitude is expensive, inflexible, and hard to join with operational data. It also wants AI agents to self-serve analytics. Assumptions: a B2B collaborative AI workspace with prepaid team credits (A1), a credit ledger in the app database and a CRM (A2), about 30M events a month (A5), BigQuery and dbt owned by a data team of one or two (A6).

## Options considered

| Option | For | Against |
|---|---|---|
| Keep Amplitude, import operational data into it | No migration; PMs keep the UI | Keeps cost and inflexibility; joins stay limited; agents can't query it well. Does not fix the stated problem |
| Switch to Mixpanel or PostHog Cloud | Fast; familiar UI; PostHog has SQL | Still a separate copy of the data, so the join problem remains |
| Self-host (PostHog self-hosted, ClickHouse) | Cheapest per event at very large scale | Someone must run it: upgrades, backups, on-call. Wrong trade for one or two AEs |
| Warehouse-native analytics app (Mitzu, Kubit, Amplitude warehouse-native) | PM-friendly UI, no data copy | Another licence, and still needs the warehouse and models first |
| **Warehouse + dbt + semantic layer + BI + agent interface** | One copy of all data; any join; governed metrics for humans and agents; fully managed | PMs lose some point-and-click exploration; metric changes go through code review |

## Decision

RudderStack loads events into a managed warehouse next to billing, CRM and app data. dbt models and tests them. Metrics are defined once and read by both a BI tool and an MCP server for agents. A warehouse-native analytics app is an optional add-on after cutover, only if PMs need it.

## Why

- It is the only option that removes the join problem at the root: everything is in one place, joined with SQL.
- Agents need governed definitions and a queryable store. A warehouse with a semantic layer gives both; a closed event tool gives neither.
- Every piece is managed, so a team of one or two can own it (see "Who runs it" in the plan).
- It is the standard modern pattern, so hiring, tooling and documentation are easy.

## What we give up

- PMs' drag-and-drop funnels and retention charts, until a warehouse-native app is added (if ever).
- Amplitude's built-in identity merge: we own that logic (decision 0007).
- Instant metric creation: a governed metric is a pull request.
- A migration project of about 6 to 8 weeks of AE time ([estimates](../estimates.md)).

## Likely challenges and our answers

- **"PMs will hate losing Amplitude."** That is why check 7 in plan section 9 is a PM trial before cancelling, and why a warehouse-native app is a named add-on. We would rather add a UI on top of one source of truth than keep a second source of truth.
- **"Isn't the warehouse more expensive than you think?"** At about 30 GB a month raw, storage is small and compute is driven by our own builds. Check 5 measures one real month before committing.
- **"Why not just PostHog?"** It solves the cost but not the join: billing and CRM data would still live elsewhere. If session replay turns out to be needed, PostHog is a good candidate for that one job.

## If our assumptions are wrong

| Alternative assumption | Best choice then | Why |
|---|---|---|
| Amplitude Experiment or Audiences are heavily used (A4) | Warehouse stack for analytics, but keep Amplitude Experiment (or move to a warehouse-native experimentation tool such as Eppo or Statsig) until a separate migration | Experimentation is a second product; replacing it at the same time doubles the risk |
| No one can own dbt and the warehouse (A6) | PostHog Cloud as the single product analytics tool, with its data warehouse sync for billing and CRM | Managed end to end; the join problem is reduced, not solved, but nothing needs an owner |
| Very large scale: billions of events a month with sub-second exploration needs (A5) | Warehouse for joins and governed metrics, ClickHouse (or PostHog self-hosted on it) for interactive event exploration | Scan-heavy exploration at that volume is ClickHouse's strength |
| PMs' daily work depends on point-and-click funnels | Chosen stack plus a warehouse-native analytics app (Mitzu, Kubit or Amplitude warehouse-native) from day one | Keeps the UI without a second copy of the data |
| Cost is the only problem and joins don't matter | Renegotiate Amplitude or move to Mixpanel / PostHog | Cheapest migration if the join problem isn't real |
