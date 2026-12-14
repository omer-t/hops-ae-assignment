# 0006: Semantic layer in the prototype is dbt metric models plus a catalog

- **Status:** Proposed
- **Date:** 2026-12-14
- **Plan section:** [7.1 Stack](../plan.md#71-stack-by-the-ponytail-ladder), [11. Skips](../plan.md#11-what-we-deliberately-skip)

## Context

"One definition per metric" is the core of reliable answers (plan section 4). Humans and agents must read the same definition. We need the smallest thing that guarantees that.

## Options considered

| Option | For | Against |
|---|---|---|
| Fixed-grain metric tables in dbt (`metric_wau`, ...) + a `metrics.yml` catalog | Simple, testable against the answer key, any SQL client reads it | Only the dimensions we pre-built; new slices need a model change |
| dbt Semantic Layer / MetricFlow | Industry standard; any slice generated from one definition | More setup and concepts; extra dependency; harder to explain fully in the interview |
| Cube | Strong API and caching; good for apps | Another service to run |

## Decision

In the prototype, each metric is a dbt model at a fixed grain with the needed breakdowns, described in a catalog. In production, move to MetricFlow or Cube when people need ad hoc slicing of governed metrics. The code carries a `shortcut:` comment saying so.

## Why

- It delivers the property that matters (one tested definition) with the least machinery.
- Every number can be traced to readable SQL, which is what we will be asked to explain.
- The upgrade path is clear and doesn't throw away work: the marts and definitions carry over.

## What we give up

Arbitrary slicing of governed metrics. An agent asking for WAU by a dimension we didn't pre-build must fall back to `run_sql`, which is labelled ungoverned.

## Likely challenges and our answers

- **"This isn't a real semantic layer."** It's the smallest one: a single place where each metric is defined and documented. MetricFlow is the named next step, with the trigger "people need slices we didn't pre-build".
- **"Won't metric tables multiply?"** Yes, past a handful of metrics and dimensions. That is the trigger to move to MetricFlow.

## If our assumptions are wrong

| Alternative assumption | Best choice then | Why |
|---|---|---|
| More than about ten governed metrics, or frequent requests for new breakdowns | dbt Semantic Layer (MetricFlow) | Generates any slice from one definition |
| Metrics must be served to an application or many tools with caching | Cube | Strong API and caching layer |
| Hops' BI tool has its own semantic layer that teams already use (for example Looker) | Define metrics there and expose them to agents through it | One definition, already where people work |
