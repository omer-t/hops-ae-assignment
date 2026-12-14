# Plan: retiring Amplitude without losing product analytics

Status: built. The prototype in this repository follows this plan; the [README](../README.md) is the short version. The brief is in [ASSIGNMENT.md](../ASSIGNMENT.md).

This plan follows the Ponytail principles ([source](https://github.com/DietrichGebert/ponytail)): build the smallest thing that fully answers the brief, reuse what already exists before writing anything new, and never cut validation, security or tests. Every component below has to answer "does this need to exist?" and anything left out is named in [What we deliberately skip](#11-what-we-deliberately-skip).

Each non-trivial decision has its own record in the [decision log](decisions/README.md), with the options, the trade-offs and the challenges we expect in the interview.

## 0. Scope and budget

> **The prototype builds only what the three metrics need end to end; everything else is described, not built ([0024](decisions/0024-scope-build-core-describe-rest.md)).** Four limits drive this: Claude usage, build time, the candidate's time to learn every detail, and the interviewers' attention.

| Built and demoed | Described only (decision record or operations doc) |
|---|---|
| RudderStack-shaped events + credit ledger with 5 planted problems: duplicates, anonymous → user stitching (incl. two devices), internal users, a dropped client purchase event, a refunded first top-up | Clock skew, late events, bots, event renames, shared devices (0007, 0017, 0018) |
| dbt models for WAU, the funnel and week-4 retention by channel, tested against an answer key | CDC updates and deletes (0021), CRM and enterprise deals (0020) |
| Agent access through an existing read-only DuckDB MCP server + `agent/SKILL.md` (0025) | BigQuery access controls, policy tags, audit logs (0022) |
| 5 golden questions with known answers | Monitoring and alerting (0017), cost (estimates.md) |
| `make demo` | Migration and parallel run (section 9) |

**Reuse, don't build:** dbt's built-in tests (plus `dbt_utils` if needed), DuckDB, `mcp-server-motherduck` for agents, the RudderStack schema as published. The only custom code is the data generator.

**Work plan:** generator, then one thread for the dbt models and metrics, then one thread for the agent setup and the README. Each lands as one PR.

**What the candidate must know cold** (learn these first): decisions [0002](decisions/0002-retire-amplitude-warehouse-centric.md) (architecture), [0007](decisions/0007-identity-stitching.md) (identity), [0008](decisions/0008-definition-of-active.md) (active), [0020](decisions/0020-metrics-for-credit-pricing.md) (paid and revenue on credits), [0010](decisions/0010-third-metric-retention-by-channel.md) (third metric), [0025](decisions/0025-reuse-existing-mcp-server.md) (agents), [0024](decisions/0024-scope-build-core-describe-rest.md) (scope). The rest can be read on demand.

## 1. What we will hand in

| Brief asks for | Deliverable | Where |
|---|---|---|
| Short design overview | README: the problem, the architecture, the decisions, the trade-offs, in about two pages | `README.md` |
| Assumptions and questions | Assumptions and questions, with what changes if each is wrong | README, from plan sections 2 and 3 and `docs/context.md` |
| Checks before committing to a design | A pre-commit checklist with pass/fail criteria | section 9, copied into the README |
| Estimates with method | Volume and cost estimates with the arithmetic shown | `docs/estimates.md` |
| Alternatives | A comparison table and why we chose ours, what we give up | README + section 5 |
| Prototype, three metrics end to end | Synthetic data, dbt models, metric definitions, agent setup, tests | `generator/`, `dbt/`, `agent/` |
| Ongoing ownership | Data quality, schema change, sensitive data, failure risks and their detection | `docs/operations.md` |
| Interview prep | Likely challenges and answers | Each decision record's "Likely challenges" section; no separate doc |

One command (`make demo`) runs the whole thing from nothing: generate data, build models, run tests, ask the three questions.

## 2. Assumptions (to state in the hand-in)

> **Update 2026-12-14:** public information about Hops and the role replaced several of these guesses. See [context.md](context.md). A1, A2 and A6 are revised below, and the [decision log](decisions/README.md) reflects them.

We know nothing about Hops' product, so we pick a shape that is common and say so. Each assumption names what would change if it is wrong.

| # | Assumption | If wrong |
|---|---|---|
| A1 | **Known:** B2B collaborative AI workspace. Users belong to teams; a team shares a prepaid credit balance (5,000 free credits, then top-ups). Chat and docs are free, AI work uses credits. Enterprise deals are sales-led. | Metrics follow this model ([0020](decisions/0020-metrics-for-credit-pricing.md)). |
| A2 | Billing is a credit ledger (grants, purchases, consumption, expiries, refunds) in the app database, replicated by CDC. CRM is either Hops' own (Hops runs its CRM on Hops) or an external tool. | Only the ingestion path changes ([0021](decisions/0021-cdc-for-app-data.md)). |
| A3 | RudderStack already sends events to Amplitude and can send to a warehouse destination. | If RudderStack is client-only with no warehouse destination, add one; it is a config change, not a build. |
| A4 | Amplitude is used for charts, funnels, retention, cohorts and user lookup. Not for Experiment, session replay or Audiences syncs. | If Experiment or Audiences are used, they need their own replacement (section 4). This is the first question to ask. |
| A5 | Scale: about 50k monthly active users, about 30M events a month (derivation in section 10). | Above roughly 1B events a month, warehouse choice and partitioning matter more; the design still holds. |
| A6 | **Known:** BigQuery and dbt on GCP, owned by this role. A data team of one or two. | Decided: BigQuery ([context](context.md)). |
| A7 | Weeks are ISO weeks, Monday to Sunday, in UTC. | A different time zone is one macro change; we will show where. |

## 3. Questions for Hops

Asked in the hand-in, ordered by how much the answer could change the design.

1. Which Amplitude features are actually used, and by how many people? (Query the Amplitude usage report, or ask.) Experiment, session replay, Audiences and the Amplitude SDK's own autocapture each change scope.
2. Is there a warehouse today, and which? Reusing it beats picking a new one.
3. What is "active" for Hops' product, and what is the key action? We will propose definitions, but these are product decisions.
4. Who asks analytics questions today, how often, and how fresh do answers need to be? Daily freshness is far cheaper than real time.
5. What sensitive data flows through events today (emails in properties, free text)? Any regulatory needs (GDPR, SOC 2, HIPAA)?
6. When does the Amplitude contract renew? That sets the migration deadline.
7. How is identity handled in the app: does `user_id` exist before email verification, can users merge or change email, are there shared devices?
8. Which agent surface do GTM, product and engineering already use (Claude, Slack, an internal tool)?

## 4. Requirements and scope: what each tool does today

### Capability map

| Capability | Today | Keep / replace / retire | Replacement |
|---|---|---|---|
| Event collection SDKs (web, mobile, server) | RudderStack | **Keep** | No change |
| Routing events to tools | RudderStack | **Keep** | Drop the Amplitude destination at cutover |
| Tracking plan / event validation | RudderStack Tracking Plans or Amplitude Data (assumed one of them) | **Keep in RudderStack** | RudderStack tracking plans, versioned in git |
| Event storage | Amplitude (closed) | **Replace** | Warehouse tables written by RudderStack's warehouse destination |
| Identity stitching (anonymous to user) | Amplitude's merge, RudderStack identify | **Replace** | A dbt identity model we own and can test |
| Charts, segmentation | Amplitude UI | **Replace** | BI tool on a semantic layer, plus agents |
| Funnels, retention, cohorts | Amplitude UI | **Replace** | Metric models in dbt, exposed through the semantic layer |
| User lookup / event stream for support | Amplitude user lookup | **Replace (thin)** | One BI view over the event table, PII-restricted |
| Joining product data with billing / CRM | Hard (Amplitude imports) | **New** | Same warehouse, plain SQL joins |
| AI agent self-serve | Not possible on Amplitude data | **New** | MCP server over governed metrics |
| Experiment, session replay, Audiences | Assumed unused (A4) | **Retire or ask** | If used: experiment analysis in the warehouse; replay via a dedicated tool; Audiences via RudderStack reverse ETL |

### How people and agents get reliable answers

Reliability comes from three rules, not from tooling:

1. **One definition per metric, in code.** WAU, the funnel and retention are defined once in dbt and the semantic layer. The BI tool and the agent both read that definition. Nobody, human or agent, writes their own WAU query.
2. **Agents query metrics first, raw SQL second.** The agent's primary tool returns a governed metric for given dimensions and dates. A read-only SQL tool exists for questions the metrics do not cover, restricted to modeled tables, and the answer must say it is off the governed path.
3. **Every answer shows its working.** The agent cites the metric definition, the filters, the date range and the data freshness. A tested set of golden questions (section 7.5) catches regressions.

## 5. Alternatives

### Options considered

| Option | What it is | Pros | Cons | Verdict |
|---|---|---|---|---|
| **Keep Amplitude, import operational data into it** | Amplitude's warehouse imports / cohort syncs | No migration, PMs keep the UI | Keeps the cost and the inflexibility named in the brief; joins stay limited; agents can't reach it well | Rejected: does not fix the stated problem |
| **Switch to another event tool (Mixpanel, PostHog Cloud)** | Replace one closed store with another | Familiar UI, fast to start | Same silo problem; PostHog is better on SQL access but still a second copy of the data | Rejected as the core; PostHog worth noting if session replay is needed |
| **Self-hosted event analytics (PostHog self-hosted, ClickHouse + custom)** | Run the store ourselves | Cheapest per event at large scale | Someone has to run ClickHouse, upgrades, backups, on-call; for a team of one or two AEs this is the wrong trade | Rejected at this scale (A5, A6) |
| **Warehouse-native product analytics app (Mitzu, Kubit, Amplitude's warehouse-native mode, etc.)** | Product analytics UI that queries our warehouse | PMs keep a funnel/retention UI with no copy of data | Another licence; still need the warehouse and models first | **Optional add-on** after cutover, only if PMs need click-through funnels the BI tool can't give |
| **Warehouse + dbt + semantic layer + BI + agent interface** | RudderStack writes to the warehouse; dbt models; metrics defined once; BI and agents read them | Joins with any data; one source of truth; agents get governed metrics; all managed services, nobody runs servers | PMs lose some point-and-click exploration; metric changes go through code review | **Chosen** |

### Warehouse choice (for production, not the prototype)

| | BigQuery | Snowflake | ClickHouse Cloud | MotherDuck |
|---|---|---|---|---|
| Ops burden | None | None | Low | None |
| RudderStack destination | Yes | Yes | Yes | Check |
| dbt adapter | Mature | Mature | Good | Good (dbt-duckdb) |
| Fit at 30M events/month | Good, cheap on-demand | Good | Very fast, more modelling care | Good, younger product |

Recommendation: whichever warehouse Hops already has. If none, BigQuery or Snowflake, decided by the cloud Hops runs on. ClickHouse only if sub-second interactive exploration over billions of events becomes a requirement. The prototype runs on DuckDB because it is free, local and speaks the same SQL; the dbt project moves to BigQuery or Snowflake with an adapter change and a few function renames (we will list them).

### What we give up by choosing this

- PMs' drag-and-drop funnel and retention UI, until (if ever) a warehouse-native app is added.
- Amplitude's out-of-the-box identity merge: we own the logic, which is more work and also more control.
- Instant metric creation: a new governed metric is a pull request, not a click. Ad hoc exploration stays possible in the BI tool and via the agent's SQL tool.
- Real-time data: the default is hourly or daily builds. Fine for the stated use cases; ask (question 4).

### Who runs it

All managed services: RudderStack (already paid for), a managed warehouse, dbt Core in CI (or dbt Cloud), a hosted BI tool, the MCP server as one small stateless service. Ownership is one analytics engineer, with about 20 percent of their time on upkeep once migrated (estimate in section 10). No servers to patch, no on-call beyond "the daily build failed", which pages the AE in working hours.

## 6. Target architecture

```
 Web / mobile / server SDKs
            |
       RudderStack  ── tracking plan (git) validates events
            |
            |  warehouse destination (raw tables: tracks, identifies, pages, one table per event)
            v
 ┌──────────────────────── Warehouse ─────────────────────────┐
 │  raw.rudderstack.*   raw.app.* (CDC) raw.crm.*  raw.ads.*  │  <- app DB incl. credit ledger
 │            \             |              |          /       │     managed ELT (Fivetran or
 │             v            v              v         v        │     Airbyte), or RudderStack
 │  staging:   clean, dedupe, rename, cast, mask PII          │     sources if already licensed
 │  intermediate: identity graph (anonymous_id -> user_id)    │
 │  marts:     dim_users, dim_accounts, fct_events,           │
 │             fct_credit_ledger, fct_team_revenue          │
 │  metrics:   semantic layer: WAU, funnel, retention, MRR    │
 └────────────────────────────────────────────────────────────┘
            |                                   |
       BI tool (humans)                  MCP server (agents)
                                   existing MCP server, read-only, metrics + marts only
```

Orchestration: `dbt build` on a schedule in CI (GitHub Actions or dbt Cloud). No Airflow until there is more than one pipeline to orchestrate.

## 7. The prototype

### 7.1 Stack, by the Ponytail ladder

| Need | Choice | Why this rung |
|---|---|---|
| Warehouse | DuckDB file | Free, local, real SQL; one file, no server |
| Transformations, tests, docs | dbt Core + dbt-duckdb | Industry standard, gives tests and lineage for free |
| Synthetic data | One Python script, standard library + DuckDB | No Faker or pandas unless they save real code |
| Semantic layer | dbt models as metric tables + a YAML catalog the agent reads | Smallest thing that gives "one definition per metric". MetricFlow or Cube named as the production upgrade, with a `shortcut:` note |
| Agent access | Existing open-source MCP server (`mcp-server-motherduck`) on a restricted, read-only DuckDB file, plus a skill (0025) | MCP is what Claude and other agents speak natively; no server code to write |
| Task runner | Makefile | Already on every machine |
| Tests | dbt tests, pytest for the generator, golden questions for the agent's database | Each has logic with branches |

### 7.2 Synthetic data

Shaped exactly like RudderStack's warehouse schema so the dbt staging models would work unchanged on real data:

- `rudderstack.tracks` (`id`, `anonymous_id`, `user_id`, `event`, `event_text`, `timestamp`, `original_timestamp`, `sent_at`, `received_at`, `context_*` columns including `context_campaign_source/medium/name`, `context_library_name`), plus per-event tables like `rudderstack.signed_up` with event properties as columns.
- `rudderstack.identifies` (`anonymous_id`, `user_id`, `email`, `timestamp`, traits).
- `rudderstack.pages` (`anonymous_id`, `user_id`, `url`, `referrer`, `context_campaign_*`).
- `app.users`, `app.workspaces`: the application database, the source of truth for who signed up.
- `app.credit_ledger`: one row per credit movement per team (free grant, purchase with amount and currency, consumption by an AI action, expiry, refund), delivered as CDC change rows ([0020](decisions/0020-metrics-for-credit-pricing.md), [0021](decisions/0021-cdc-for-app-data.md)).
- `app.users_changes`: a small CDC change log (an email update, a deleted user).
- `crm.companies`, `crm.contacts` (lead source, lifecycle stage, owner).

Population: about 5,000 visitors over 16 weeks, about 1,500 signups, about 20 percent reach the key action, about 8 percent pay. Small enough to run in seconds, large enough for weekly numbers to be stable. Fixed random seed.

**Messy cases planted on purpose**, each with a test that proves the model handles it:

| Messy case | How it shows up | Handled in |
|---|---|---|
| Duplicate delivery | Same `id` twice (SDK retry) | staging dedupe on `id` |
| Clock skew | Device clock hours off: `original_timestamp` wrong, `sent_at`/`received_at` right | staging: corrected timestamp = `received_at - (sent_at - original_timestamp)`, RudderStack's own rule |
| Late events | Event arrives days later | incremental model lookback window |
| Pre-signup anonymous browsing | Pages with only `anonymous_id`, then identify at signup | identity graph |
| One user, many devices | Several `anonymous_id`s for one `user_id` | identity graph |
| Shared device | One `anonymous_id` later identifies as two users | identity rule: anonymous events before the first identify go to the first user; flagged |
| Internal and test users | `@hops-internal` emails, test workspaces | `is_internal` flag, excluded from metrics |
| Bots | Bursts of page views with no identify | excluded by rule (events/minute threshold), counted separately |
| Event renamed | `Signed Up` until week 8, then `signup_completed` | an event-alias seed table in dbt |
| Missing client event | Ad blockers drop 10 percent of `Subscription Started` events | paid comes from billing, not events; the gap is reported |
| Email casing / whitespace | `Ana@X.com ` vs `ana@x.com` | normalised before joining CRM |
| Credit edge cases | Free grant only, refunded first top-up, top-up used over months, credits expiring unused, non-USD | "paid" and revenue rules (7.3, 0020) and a currency seed |
| CDC updates and deletes | A user changes email; a user is deleted | current-state staging and delete handling (0021) |

The generator also writes an **answer key** (`expected/*.csv`): the true WAU per week, true funnel counts and true retention per channel, computed from the generator's own clean truth before noise is added. The tests compare the dbt output to the answer key. This is the strongest check we can give on synthetic data: it proves the models recover the truth through the mess.

### 7.3 The three metrics

#### Metric 1: Weekly active users (WAU)

- **Active user**: a canonical (stitched) user who performs at least one *meaningful* event in the ISO week. Meaningful events are an allowlist in a seed file (for example creating, editing, sharing, inviting). Page views, logins and app opens do not count: they measure visits, not use. We also publish a "broad WAU" (any identified event) so the gap is visible.
- **Excluded**: internal users, test workspaces, bots, anonymous-only visitors (they have no user to count; reported as weekly visitors instead).
- **Grain**: one row per week, with breakdowns by plan, signup cohort and acquisition channel.
- **Checks**: answer-key match; WAU ≤ total users created to date; week-over-week change outside ±30 percent raises a warning; reconciliation against Amplitude's WAU during the parallel run (expected small differences, each explained by a named rule, for example bot exclusion).

#### Metric 2: Funnel, signup → first key action → paid

- **Signup**: the user's row in `app.users` (source of truth), not the client `Signed Up` event, which ad blockers can drop. The event count is compared to the table as a tracking health check.
- **First key action**: the first AI action (agent run or skill run) within 14 days of signup.
- **Paid**: the user's team makes its first credit top-up purchase, not fully refunded within 14 days, or signs an enterprise deal (CRM closed-won), within 30 days of signup. Comes from the credit ledger and CRM, not events ([0020](decisions/0020-metrics-for-credit-pricing.md)).
- **Order**: strict. A user who pays before the key action counts at "paid" but is flagged as out of order and reported separately.
- **Cohort**: signup week. Recent cohorts that have not had a full 30 days are marked incomplete, not shown as low conversion.
- **Checks**: answer-key match; counts never increase down the funnel; paid count reconciles exactly to billing for the same users; incomplete cohorts flagged.

#### Metric 3 (our choice): Week-4 retention and revenue by acquisition channel

Why this one: it needs everything Amplitude struggles with in one query: anonymous pre-signup touch attribution (identity stitching), product activity (events), revenue (billing) and lead source (CRM). It answers a real GTM question: "which channels bring users who stay and pay?"

- **Channel**: from the user's earliest page view over all their stitched devices, classified by the `channel_mapping` seed: a UTM rule first (paid search, partner), then the referrer domain (organic search), else direct. In production, the CRM lead source comes before direct, and we show how many users fall to each fallback.
- **Retained in week 4**: active (WAU definition) in days 22 to 28 after signup.
- **Revenue**: usage revenue in the first 30 days (credits consumed × price paid per credit, free credits at $0), plus bookings shown beside it, normalised to USD ([0020](decisions/0020-metrics-for-credit-pricing.md)).
- **Output**: per signup cohort and channel: signups, week-4 retained share, paid share, usage revenue per signup.
- **Checks**: answer-key match; channel shares sum to 100 percent; small cells (fewer than 20 users) flagged so the agent does not over-read them.

### 7.4 dbt project layout

Built ([0027](decisions/0027-dbt-models-tested-against-answer-key.md)). `make build` generates the data and runs `dbt build`: seeds, models and every test, into `data/warehouse.duckdb`, in seconds.

```
dbt/
  models/
    staging/        stg_rudderstack__tracks, __pages, __identifies   dedupe on message id, PII dropped
                    stg_app__users, stg_app__teams, stg_billing__credit_purchases, __credit_ledger
    intermediate/   int_identity_map         device -> user (0007)
                    int_first_touch          earliest page view over all devices -> channel (0010)
                    int_consumption_valued   credits consumed x price paid, oldest first (0020)
                    int_weeks                ISO week spine
    marts/          fct_events               deduplicated, stitched, flagged by the event catalog
                    dim_users                one row per user: every fact the metrics need
    metrics/        metric_wau, metric_signup_funnel, metric_retention_by_channel
  tests/            answer-key diffs (users, each metric, identity, pre-signup pages, duplicates),
                    every consumed credit valued
```

Seeds are read in place, not copied: `generator/reference/` (event catalog, channel rules) so the models and the key share one definition, and `expected/` (the answer key) into an `answer_key` schema used only by tests. "Now" is the `as_of` variable, the generator's cutoff, so results do not change with the day you run them.

Every key gets `unique` / `not_null` / `relationships` / `accepted_values` tests where they apply, and every model a description, because the descriptions are what the agent reads. Not built: `dim_teams` and team revenue models (one user per team in the data), an event alias seed, FX rates, CRM, a separate `metrics.yml` catalog (the model descriptions serve).

### 7.5 Agent access

Built ([0025](decisions/0025-reuse-existing-mcp-server.md)); we reuse an existing server instead of writing one:

- `make agent` writes `data/agent.duckdb` after every dbt test passes: the three metric tables plus `dim_users` and `fct_events`, without internal users or device ids ([`agent/export.sql`](../agent/export.sql)).
- [`.mcp.json`](../.mcp.json) runs the open-source DuckDB MCP server (`mcp-server-motherduck` 1.1.1) on that file: read-only by default, with file access turned off and locked, so the agent can't read other files or attach the raw database.
- [`agent/SKILL.md`](../agent/SKILL.md) says which table answers which question, the definitions to quote, what to cite, when to say "I don't know", and the wrong-answer loop.
- **Golden questions** ([`agent/golden_questions.yml`](../agent/golden_questions.yml)): five questions with the answer an agent should give, its SQL and the expected result from the answer key. `make demo` runs them against the agent's database. One is the planted wrong answer: counting paid teams from the client purchase event gives 57 instead of 61.
- Production equivalent: Google's MCP tools for BigQuery with an agent service account limited to `metrics` and `marts`.

### 7.6 Repository layout

```
ASSIGNMENT.md      the brief, unchanged
README.md          design overview and how to run
Makefile           make demo / make test
generator/         generate.py, test_generate.py, reference/ (event catalog, channel rules)
expected/          the answer key the generator writes
dbt/               the dbt project
agent/             export.sql, SKILL.md, golden_questions.yml, golden.py
.mcp.json          the agent's MCP server (existing, read-only)
docs/              plan.md, context.md, estimates.md, operations.md, decisions/
```

## 8. Ongoing ownership

### Data quality and monitoring

- dbt tests on every build; a failed test blocks downstream models from publishing (`dbt build` fails fast).
- Source freshness checks on every raw source (warn at 6 hours, error at 24, tuned later).
- Volume checks: daily event count per event name against a trailing 4-week same-weekday median; ±40 percent alerts. Catches a broken SDK release or a dropped destination.
- Reconciliations as tests: signup events vs `app.users`, paid users vs billing, CRM accounts vs workspaces.
- Alerts go to one Slack channel with an owner. Prototype: shown as tests and a documented alert rule, not wired to Slack.

### Schema and event changes

- The tracking plan lives in git and RudderStack enforces it; a new or changed event is a pull request reviewed by the AE.
- Renames go through the `event_aliases` seed so history stays continuous (demonstrated with the planted rename).
- dbt model contracts on marts: a breaking column change fails CI instead of silently breaking dashboards and agents.
- Unknown events land in raw but do not reach metrics until added to the allowlist; a daily report lists new event names.

### Sensitive data

- PII (email, name, IP) is read only in staging, hashed or dropped before marts, except in one restricted `dim_users_pii` model.
- Roles: AE (all), analysts (marts), agent service account (marts and metrics, no PII model). Column masking in production warehouses that support it.
- A scan test fails the build if an email-shaped string appears in event properties in marts.
- Deletion requests: delete by `user_id` across raw tables via a documented procedure, plus RudderStack's suppression; the identity graph makes sure all of a user's anonymous ids are covered.
- Agent audit log: every tool call and query is logged with the asking user.

### Main failure risks and how we detect them

| Risk | Effect | Detection |
|---|---|---|
| SDK release stops sending an event | Metric silently drops | Volume check per event name |
| RudderStack warehouse sync stalls | Stale numbers | Source freshness |
| Identity bug double-counts users | WAU inflated | Users-per-person ratio check; answer-key-style fixture tests on identity logic |
| Event renamed without alias | Funnel step goes to zero | Volume check + new-event-name report |
| Billing schema change | Paid counts wrong | Billing reconciliation test |
| Agent answers with ad hoc SQL that is wrong | Bad decisions | Governed tools first; "ungoverned" label; golden question tests; audit log review |
| PII leaks into a property | Compliance risk | PII scan test; agent role has no PII access |
| Metric definition drifts between BI and agent | Two answers to one question | Both read the same metric models; no metric logic in BI |

## 9. Checks before committing to the design

Run these against real data before signing up for anything or cancelling Amplitude:

1. **Usage audit**: list the Amplitude charts and features actually used in the last 90 days. Pass: every used capability has a home in section 4.
2. **Raw data audit**: turn on the RudderStack warehouse destination for two weeks. Pass: event volume within 2 percent of what Amplitude received, schema as expected.
3. **Identity check**: compare our stitched user count with Amplitude's for the same period. Pass: within a few percent, and every gap explained by a rule.
4. **Parallel run**: four weeks of WAU, funnel and retention from both systems side by side. Pass: within 2 to 5 percent, differences explained.
5. **Cost check**: one month of real warehouse spend for loading and building, extrapolated. Pass: total below the Amplitude cost by a margin worth the migration work.
6. **Agent check**: the golden questions answered correctly by an agent, plus five real questions from GTM, product and engineering staff. Pass: they trust the answers.
7. **PM check**: the two or three PMs who use Amplitude most try the BI tool for a week. Pass: they can do their routine work, or we know which warehouse-native app to add.

## 10. Estimates (method shown, real numbers to be verified)

- **Events**: 50k MAU × about 15 active days a month × about 40 events a day ≈ 30M events a month. At about 1 KB per event in raw form, about 30 GB a month, about 360 GB a year. Small for any modern warehouse.
- **Warehouse cost**: storage at this size is a small line item; compute is driven by dbt builds and queries, so incremental models on the large event tables keep it down. We will look up current list prices for the chosen warehouse when writing `docs/estimates.md` and show the multiplication; until then this is an order-of-magnitude statement, not a number.
- **Amplitude cost**: depends on plan and MTU / event volume; we will state the public pricing we can find and mark the gap to Hops' actual contract as a question.
- **People**: build and migration about 6 to 8 weeks for one AE (2 weeks raw + staging, 2 weeks identity + marts, 1 to 2 weeks metrics + agent, 2 weeks parallel run). Steady state about one day a week for upkeep, tracking plan reviews and new metrics.

Each estimate states its inputs so the interviewers can change one and see the effect.

## 11. What we deliberately skip

Named so the omission is a choice, not a gap. Each can be added if a requirement calls for it.

- Streaming / real-time pipelines (Kafka, real-time dashboards): no stated need for sub-hour freshness.
- Airflow or Dagster: one dbt project on a schedule needs no orchestrator.
- A custom UI: the BI tool and the agent cover it.
- MetricFlow / Cube in the prototype: dbt metric models plus a catalog do the job at this size. Marked in code as `shortcut: metrics are fixed-grain tables, move to MetricFlow or Cube when ad hoc slicing of governed metrics is needed`.
- Reverse ETL, experimentation analysis, session replay: assumed unused (A4).
- LLM-in-the-loop evals: the golden questions test the data and the SQL an agent should write, not a live agent.
- Docker: `pip install -r requirements.txt` and `make demo` are enough for a local prototype.

## 12. Build order

One PR per step, each green on its own:

1. Plan and decisions (done).
2. Generator + answer key + its test (done).
3. dbt models: staging, identity, marts, the three metrics, answer-key tests (done).
4. Agent setup (`agent.duckdb`, MCP config, `SKILL.md`, golden questions) and the README with the highlighted alternatives table (done).
5. Final pass by the candidate: run `make demo`, read the README and the must-know decisions.

## 13. Decisions to confirm

These are proposals; changing any of them changes the plan above.

- Third metric: week-4 retention and revenue by acquisition channel ([0010](decisions/0010-third-metric-retention-by-channel.md)).
- Production warehouse: BigQuery, which Hops already runs (settled, see [context](context.md)).
- Revenue and "paid" on prepaid credits: usage revenue and first top-up ([0020](decisions/0020-metrics-for-credit-pricing.md)).
- Semantic layer in the prototype: dbt metric models + catalog, not MetricFlow ([0006](decisions/0006-semantic-layer-metric-models.md)).
- Agent interface: existing DuckDB MCP server on a restricted database, plus a skill ([0025](decisions/0025-reuse-existing-mcp-server.md)).
- Scope: build the core, describe the rest ([0024](decisions/0024-scope-build-core-describe-rest.md)).
- "Active" means meaningful actions, not logins or page views ([0008](decisions/0008-definition-of-active.md)).

The full list is in the [decision log](decisions/README.md).

## 14. If our assumptions are wrong

> **The decisions above are our best choice under the assumptions in section 2. This table shows what we would choose instead if an assumption turns out wrong.** Each row links to the decision record, which has the full table and reasoning. The pre-commitment checks in section 9 and the questions in section 3 are how we would find out.

| If instead... | Decision affected | Best choice then |
|---|---|---|
| Amplitude Experiment or Audiences are heavily used (A4) | [0002](decisions/0002-retire-amplitude-warehouse-centric.md) | Keep the warehouse plan for analytics; keep Experiment, or move to a warehouse-native experimentation tool, as a separate migration |
| Nobody can own dbt and a warehouse (A6) | [0002](decisions/0002-retire-amplitude-warehouse-centric.md) | PostHog Cloud with its warehouse sync for billing and CRM |
| PMs depend daily on point-and-click funnels | [0002](decisions/0002-retire-amplitude-warehouse-centric.md) | Add a warehouse-native analytics app from day one |
| Billions of events a month with sub-second exploration (A5) | [0002](decisions/0002-retire-amplitude-warehouse-centric.md) | BigQuery for joins; BI Engine, then ClickHouse only if needed, for event exploration |
| Finance defines MRR as top-up bookings, not credits consumed | [0020](decisions/0020-metrics-for-credit-pricing.md) | Bookings as MRR, usage revenue as a health metric |
| Most revenue is enterprise contracts | [0020](decisions/0020-metrics-for-credit-pricing.md) | Contract MRR as headline, usage as expansion signal |
| Free-credit abuse is the bigger problem | [0010](decisions/0010-third-metric-retention-by-channel.md) | Third metric becomes free-credit abuse rate |
| Interviewers care more about robustness than speed | [0026](decisions/0026-generator-shape-and-scope.md) | Add clock skew, late events and a rename to the generator (about 60 lines, three tests) |
| Real Hops data is available | [0026](decisions/0026-generator-shape-and-scope.md) | Validate against a trusted reference report; keep the key for edge cases |
| Teams have many members | [0027](decisions/0027-dbt-models-tested-against-answer-key.md) | Add `dim_teams` for paid and revenue, so a team's top-up is not counted once per member |
| Enterprise customers require full data separation | [0022](decisions/0022-bigquery-native-access-controls.md) | Per-customer row access policies or datasets |
| A real-time product need (question 4) | [0003](decisions/0003-keep-rudderstack.md), [0014](decisions/0014-batch-orchestration-no-streaming.md) | A stream for that one use case, batch for the rest |
| Hops already relies on RudderStack Profiles | [0003](decisions/0003-keep-rudderstack.md), [0007](decisions/0007-identity-stitching.md) | Use Profiles, validated against our identity rules |
| The app supports account merges (question 7) | [0007](decisions/0007-identity-stitching.md) | Add a merge table from the app before stitching |
| Many shared devices (B2C) | [0007](decisions/0007-identity-stitching.md) | Don't backfill anonymous events to users |
| Hops already has a definition of active (question 3) | [0008](decisions/0008-definition-of-active.md) | Use theirs |
| Mostly sales-led deals | [0020](decisions/0020-metrics-for-credit-pricing.md), [0010](decisions/0010-third-metric-retention-by-channel.md) | Paid from CRM closed-won; channel from CRM lead source |
| More than about ten metrics, or many ad hoc slices | [0006](decisions/0006-semantic-layer-metric-models.md), [0025](decisions/0025-reuse-existing-mcp-server.md) | MetricFlow, or a typed metric tool for agents |
| Agent users need different access (support sees one customer, GTM sees all) | [0025](decisions/0025-reuse-existing-mcp-server.md) | One agent service account per role, with row access policies |
| Hops standardises on an agent platform with its own connector | [0025](decisions/0025-reuse-existing-mcp-server.md) | Expose the same metrics there |
| Interviewers expect a broad, production-like build | [0024](decisions/0024-scope-build-core-describe-rest.md) | Add CDC deletes, then CRM, then monitoring, in that order |
| Regulated data (question 5) | [0022](decisions/0022-bigquery-native-access-controls.md) | Column encryption, region-pinned storage, stricter audit |
| Amplitude contract above about $60k a year, or below about $25k | [0016](decisions/0016-estimate-method-and-honest-savings-claim.md) | Above: lead with cost and payback. Below: argue on flexibility and agents, and cut scope |
| Many sources, several teams, or an on-call rota | [0017](decisions/0017-data-quality-gates-and-alerting.md) | Observability tool, per-owner alert routing, out-of-hours paging |
| No tracking plan culture, or one central instrumentation team | [0018](decisions/0018-event-change-control.md) | No tracking plan: rely on the unknown-event report. Central team: block unplanned events |

The [README](../README.md) carries this table, highlighted the same way.

---

Prices for Amplitude, BigQuery, Snowflake and RudderStack are now in [estimates.md](estimates.md); ELT and BI tool prices are still unpriced. dbt-core 1.12 with dbt-duckdb 1.11 installs and builds cleanly; MetricFlow is not used (0006). Main risk: the whole design rests on assumption A4 (Experiment, replay and Audiences unused); if they are used, scope grows.
