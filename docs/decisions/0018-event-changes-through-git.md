# 0018: Event and schema changes go through git: tracking plan, alias table, model contracts

- **Status:** Proposed (described; the prototype has no renames. Built: an unknown event warns instead of failing the build and counts toward no metric)
- **Date:** 2026-12-14
- **See:** [operations.md section 2](../operations.md#2-schema-and-event-changes), [0021](other.md#0021-cdc-for-app-data) for app-database changes

<sub>In plain words: the list of what the app tracks is kept like code; every change is reviewed first, renames are mapped old-to-new so charts don't break, and surprises are reported daily.</sub>

## Context

The brief asks how we handle schema or event changes. Engineers ship new features weekly, so events get added, renamed and changed. A rename that nobody maps looks like usage dropping to zero. A removed column in billing or the CRM can break a metric silently. RudderStack already supports tracking plans (A3).

## Options considered

| Option | For | Against |
|---|---|---|
| No process: fix metrics when they break | No overhead | Breaks are found by the people reading wrong charts |
| **Tracking plan in git with review; renames in an alias table with an effective date; unknown events stored but kept out of metrics, with a daily report; dbt model contracts on marts** | Changes are reviewed where they start; history stays continuous; bypassing is visible | A pull request per tracking change slows instrumentation a little |
| Block every event not in the plan at ingestion | Strictest | Data is lost when someone forgets the plan; hard on a fast-moving team |
| Data contracts owned by every producing team | Scales to many teams | Heavy for a 30-engineer company with one data person |

## Decision

1. The tracking plan (event names, properties, types, owner, whether it counts as activity) lives in git. A new or changed event is a pull request.
2. RudderStack checks events against the plan and flags violations without dropping them at first.
3. Renames go through an `event_aliases` seed (old name, new name, date), so a metric reads both names as one.
4. Unknown events land in raw tables but stay out of metrics until added to the event catalog; a daily report lists them. In the prototype, a dbt test on `event_name` warns (it does not fail the build) and `fct_events` gives an unknown event no metric flag.
5. Staging selects columns by name, never `select *`, so a dropped column in billing or the CRM fails loudly. Marts carry dbt model contracts, so a breaking change fails CI instead of a dashboard.
6. A metric definition changes by pull request, with a changelog line saying from when the numbers changed.

## Why

- Reviewing at the source is the cheapest place to catch a mistake.
- The alias table keeps history continuous, so a rename never looks like a drop.
- The daily unknown-event report and exclusion from metrics make skipping the process visible and useless.
- Every piece is something RudderStack or dbt already does; nothing to build.

## What we give up

- Speed: instrumenting an event takes a reviewed pull request.
- Some bad events reach raw tables while enforcement only flags them.

## Likely challenges and our answers

- **"Engineers will bypass the tracking plan."** Then their event shows up in the daily report and in no metric, so bypassing gains nothing.
- **"`Signed Up` becomes `signup_completed` mid-quarter. What happens to the funnel?"** One alias row with the date; the funnel reads both names, and the volume check would have flagged the drop the next morning.
- **"Billing renames a column."** Staging selects it by name, so the build fails in staging with a clear error, before any metric is wrong.

## If our assumptions are wrong

| Alternative assumption | Best choice then | Why |
|---|---|---|
| No tracking-plan culture at Hops | Rely on the unknown-event report and the activity allowlist; skip enforcement | Process nobody follows adds nothing |
| One central instrumentation team | Block unplanned events at ingestion | One team can keep the plan complete |
| Events generated server-side from a typed schema | Generate the tracking plan from that schema | One source of truth |
| Many teams change sources at once | Data contracts owned by the producing teams | Ownership has to sit with producers at that scale |
