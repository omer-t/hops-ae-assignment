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
| **Warehouse + dbt + semantic layer + BI + agent interface** | One copy of all data; any join; governed metrics for humans and agents; fully managed | Build work up front, then ongoing upkeep; small BigQuery costs; PMs' point-and-click charts move to agents and dashboards (warehouse-native app if a PM trial shows the need) |

### Managed or self-hosted, part by part

| Part | Managed option | Self-hosted option | Our choice | Who runs it |
|---|---|---|---|---|
| Collecting app events | RudderStack Cloud (today) | RudderStack open source on our servers | Managed, as today | RudderStack; we own the tracking plan |
| Warehouse | BigQuery (Hops has it) | ClickHouse or Postgres on our servers | BigQuery | Google; we own datasets and access |
| Copying the app database (CDC) | Datastream (GCP), Fivetran | An open-source CDC tool on our own servers | Datastream, or what Hops already uses ([0021](other.md#0021-cdc-for-app-data)) | Google or the vendor; we watch freshness |
| Transformation and tests | dbt Cloud | dbt Core run by a scheduled GitHub Action | dbt Core in GitHub Actions; dbt Cloud if the team grows ([0014](other.md#0014-scheduled-dbt-builds-no-orchestrator-or-streaming)) | GitHub runs the job; the analytics engineer owns the code |
| Dashboards (BI) | Looker Studio, Looker, Metabase Cloud | Metabase or Superset on our servers | Whatever Hops already uses; otherwise Looker Studio to start (free, built for BigQuery) | The vendor; we own the metric tables it reads |
| Agent access (MCP) | Google's MCP tools for BigQuery | MCP Toolbox as our own small container | Google's tools if they support the controls we need; otherwise one Toolbox container ([0025](0025-reuse-existing-mcp-server.md)) | Google, or the analytics engineer for one stateless container |
| Scheduling | Cloud Composer (managed Airflow) | Airflow or Dagster on our servers | None: one scheduled job | Not needed |

Self-hosting any part would save licence fees only at a scale Hops does not have, and would need someone on call for servers. With a data team of one or two (A6), that person would be the analytics engineer, taking time from metrics and models. So every part is managed; the only thing we might run is a stateless MCP container.

**Fit with how Hops works.** Hops replaces bought tools with its own: it runs its CRM, support desk and project tracking on Hops, and an earlier interview confirmed that building in-house is part of the company's habits. This proposal is the analytics version of that: Amplitude's logic (who is who, what counts as active, where people came from) moves into Hops' own tested code. In-house means owning the logic, not running servers: the infrastructure stays rented (BigQuery, RudderStack Cloud), because owning servers would take the one analytics engineer away from the metrics. Dashboards and the agent can live inside Hops itself: Hops' own AI teammate reads the metric tables through the same connector and skill, with a separate dashboard tool only as a fallback.

## Decision

RudderStack loads events into a managed warehouse next to billing, CRM and app data. dbt models and tests them. Metrics are defined once and read by both a BI tool and an MCP server for agents. A warehouse-native analytics app is an optional add-on after cutover, only if PMs need it.

> **What PMs use instead of Amplitude.** Dashboards on the same tested metric tables, and AI assistants for quick questions. Before Amplitude is cancelled, the PMs who use it most try this for a week (plan section 9, check 7). If they still need drag-and-drop funnels, we add a **warehouse-native analytics app** (such as Mitzu or Kubit): Amplitude-style charts drawn directly on BigQuery, with no second copy of the data. This is a named add-on, not an afterthought.

## Why

- It is the only option that removes the join problem at the root: everything is in one place, joined with SQL.
- Agents need governed definitions and a queryable store. A warehouse with a semantic layer gives both; a closed event tool gives neither.
- Every piece is managed, so a team of one or two can own it (see "Who runs it" in the plan).
- It is the standard modern pattern, so hiring, tooling and documentation are easy.

## What we give up

- PMs' drag-and-drop funnels and retention charts, until a warehouse-native app is added (if ever).
- Amplitude's built-in identity merge: we own that logic (decision 0007).
- Instant metric creation by clicks. A governed metric is a pull request: reviewed, tested and defined once, which is a benefit. The real cost is a short wait for a new governed metric; ad hoc questions go through dashboards and agents without one.
- A migration project of about 6 to 8 weeks of AE time ([estimates](../estimates.md)).
- Ongoing ownership: someone must keep the pipeline, tests and definitions running, up to a day a week by a rough estimate.
- Storage and processing costs we did not have: BigQuery for events, about $20 a month at the assumed volume.

## Likely challenges and our answers

- **"PMs will hate losing Amplitude."** That is why check 7 in plan section 9 is a PM trial before cancelling, and why a warehouse-native app is a named add-on. We would rather add a UI on top of one source of truth than keep a second source of truth.
- **"Isn't the warehouse more expensive than you think?"** At about 30 GB a month raw, storage is small and compute is driven by our own builds. Check 5 measures one real month before committing.
- **"Why not self-host to save money?"** At about 30M events a month the warehouse costs about $20 a month ([estimates](../estimates.md)); the expensive line is people. Self-hosting adds servers, upgrades, backups and on-call for a team of one or two. It pays only at billions of events a month, and then we would hire a platform engineer to run it.
- **"Why not just PostHog?"** It solves the cost but not the join: billing and CRM data would still live elsewhere. If session replay turns out to be needed, PostHog is a good candidate for that one job.

## If our assumptions are wrong

| Alternative assumption | Best choice then | Why |
|---|---|---|
| Amplitude Experiment or Audiences are heavily used (A4) | Warehouse stack for analytics, but keep Amplitude Experiment (or move to a warehouse-native experimentation tool) until a separate migration | Experimentation is a second product; replacing it at the same time doubles the risk |
| No one can own dbt and the warehouse (A6) | PostHog Cloud as the single product analytics tool, with its data warehouse sync for billing and CRM | Managed end to end; the join problem is reduced, not solved, but nothing needs an owner |
| Very large scale: billions of events a month with sub-second exploration needs (A5) | Warehouse for joins and governed metrics, ClickHouse (or PostHog self-hosted on it) for interactive event exploration | Scan-heavy exploration at that volume is ClickHouse's strength |
| **PMs' daily work depends on point-and-click funnels** | Chosen stack plus a warehouse-native analytics app (Mitzu, Kubit or Amplitude warehouse-native) from day one | Keeps the UI without a second copy of the data |
| Hops wants every part in-house, servers included | Same design, but self-host the parts that hold no special risk (RudderStack open source, the MCP container), keep BigQuery | Owning the logic is already in-house; servers add on-call, so add them only where the saving is real |
| Cost is the only problem and joins don't matter | Renegotiate Amplitude or move to Mixpanel / PostHog | Cheapest migration if the join problem isn't real |
