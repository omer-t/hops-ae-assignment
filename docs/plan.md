# Plan: retiring Amplitude without losing product analytics

Status: built. The prototype in this repository follows this plan, and the [README](../README.md) is the short version. The brief is in [ASSIGNMENT.md](../ASSIGNMENT.md). This file keeps only what the README, [operations.md](operations.md), [estimates.md](estimates.md), [context.md](context.md) and the [decision log](decisions/README.md) do not say. Section numbers are stable IDs and gaps are intentional; the cut sections (hand-in table, prototype details, ownership, estimates, build order) live in those documents and in git history.

## 0. Scope and budget

The prototype builds only what the three metrics need end to end; everything else is described, not built ([0024](decisions/0024-scope-build-core-describe-rest.md)). Four limits drive this: Claude usage, build time, my time to learn every detail, and the reader's attention. What is built is in the [README](../README.md); what is only described is in section 7 below, [operations.md](operations.md) and the [decision log](decisions/README.md).

**Where each part of the brief is decided:**

| Brief | Plan | Decisions |
|---|---|---|
| Requirements and scope | Section 4 | [0002](decisions/0002-retire-amplitude-warehouse-centric.md), [0003](decisions/other.md#0003-keep-rudderstack), [0024](decisions/0024-scope-build-core-describe-rest.md) |
| Alternatives, managed or self-hosted, who runs it | Section 5 | [0002](decisions/0002-retire-amplitude-warehouse-centric.md), [0005](decisions/other.md#0005-prototype-on-duckdb-and-dbt), [0014](decisions/other.md#0014-scheduled-dbt-builds-no-orchestrator-or-streaming), [0016](decisions/other.md#0016-honest-estimates) |
| Example metrics: definitions, active, identity, checking the numbers | Sections 7 and 9 | [0008](decisions/0008-definition-of-active.md), [0007](decisions/0007-identity-stitching.md), [0020](decisions/0020-metrics-for-credit-pricing.md), [0010](decisions/0010-third-metric-retention-by-channel.md), [0027](decisions/0027-dbt-models-tested-against-answer-key.md), [0025](decisions/0025-reuse-existing-mcp-server.md), [0026](decisions/other.md#0026-generator-shape-and-scope) |
| Ongoing ownership: quality, changes, sensitive data, failure risks | [operations.md](operations.md) | [0017](decisions/0017-data-quality-gates-and-few-alerts.md), [0018](decisions/0018-event-changes-through-git.md), [0022](decisions/0022-bigquery-native-access-controls.md), [0021](decisions/other.md#0021-cdc-for-app-data) |

Main decisions: [0002](decisions/0002-retire-amplitude-warehouse-centric.md) (architecture), [0007](decisions/0007-identity-stitching.md) (identity), [0008](decisions/0008-definition-of-active.md) (active), [0020](decisions/0020-metrics-for-credit-pricing.md) (paid and revenue on credits), [0010](decisions/0010-third-metric-retention-by-channel.md) (third metric), [0025](decisions/0025-reuse-existing-mcp-server.md) (agents), [0024](decisions/0024-scope-build-core-describe-rest.md) (scope), [0027](decisions/0027-dbt-models-tested-against-answer-key.md) (tests against the answer key), [0017](decisions/0017-data-quality-gates-and-few-alerts.md) (data quality), [0018](decisions/0018-event-changes-through-git.md) (event changes), [0022](decisions/0022-bigquery-native-access-controls.md) (sensitive data). The rest is in [other.md](decisions/other.md), on demand.

## 2. Assumptions (to state in the hand-in)

> **Update 2026-12-14:** public information about Hops and the role replaced several of these guesses. See [context.md](context.md). A1, A2 and A6 are revised below, and the [decision log](decisions/README.md) reflects them.

Where public information is missing, we pick a shape that is common and say so. Each assumption names what would change if it is wrong.

| # | Assumption | If wrong |
|---|---|---|
| A1 | **Known:** B2B collaborative AI workspace. Users belong to teams; a team shares a prepaid credit balance (5,000 free credits, then top-ups). Chat and docs are free, AI work uses credits. Enterprise deals are sales-led. | Metrics follow this model ([0020](decisions/0020-metrics-for-credit-pricing.md)). |
| A2 | Billing is a credit ledger (grants, purchases, consumption, expiries, refunds) in the app database, replicated by CDC, because the app must check a team's balance before every AI action. CRM is either Hops' own (Hops runs its CRM on Hops) or an external tool. | Only the ingestion path changes ([0021](decisions/other.md#0021-cdc-for-app-data)). For example, if card payments are recorded in a payment provider such as Stripe, that is one more source and the billing staging models read from it. |
| A3 | RudderStack already sends events to Amplitude and can send to a warehouse destination. | If RudderStack is client-only with no warehouse destination, add one; it is a config change, not a build. |
| A4 | Amplitude is used for charts, funnels, retention, cohorts and user lookup. Not for Experiment, session replay or Audiences syncs. | If Experiment or Audiences are used, they need their own replacement (section 4). This is the first question to ask. |
| A5 | Scale: about 50k monthly active users, about 30M events a month (derivation in [estimates.md](estimates.md#1-volume-assumption-a5)). | Above roughly 1B events a month, warehouse choice and partitioning matter more; the design still holds. |
| A6 | **Known:** BigQuery and dbt on GCP, owned by this role. A data team of one or two. | Decided: BigQuery ([context](context.md)). |
| A7 | Weeks are ISO weeks, Monday to Sunday, in UTC. | A different time zone is one small change in three models; in production I would wrap it in a macro. |
| A8 | About a fifth of teams have 2 to 5 people. No Hops figure behind it; it sets the synthetic data only (question 9). | If most teams are large, or revenue is sales-led, build a team-level model (`dim_teams`, a team funnel) ([0026](decisions/other.md#0026-generator-shape-and-scope)). |

## 3. Questions for Hops

Asked in the hand-in, ordered by how much the answer could change the design.

1. Which Amplitude features are actually used, and by how many people? (Query the Amplitude usage report, or ask.) Experiment, session replay, Audiences and the Amplitude SDK's own autocapture each change scope.
2. What already lands in BigQuery today (RudderStack, app database, CRM), and who owns it?
3. What is "active" for Hops' product, and what is the key action? We will propose definitions, but these are product decisions.
4. Who asks analytics questions today, how often, and how fresh do answers need to be? Daily freshness is far cheaper than real time.
5. What sensitive data flows through events today (emails in properties, free text)? Any regulatory needs (GDPR, SOC 2, HIPAA)?
6. What does Amplitude cost today, how many events a month do you send, and when does the contract renew? The first two decide the cost case ([estimates](estimates.md)); the renewal date sets the migration deadline.
7. How is identity handled in the app: does `user_id` exist before email verification, can users merge or change email, are there shared devices?
8. Which agent surface do GTM, product and engineering already use (Claude, Slack, an internal tool)?
9. How big are your teams? The share of teams with several people decides whether a team-level model should come first.
10. How much of revenue is sales-led enterprise contracts rather than self-serve top-ups? If most, paid and revenue come from CRM deals ([0020](decisions/0020-metrics-for-credit-pricing.md)).

## 4. Requirements and scope: what each tool does today

### Capability map

In plain words: RudderStack is the pipe that collects what people do in the app, and it stays. Amplitude is where those actions are stored and turned into charts; that moves into BigQuery, Hops' data warehouse (one large database built for analysis), next to billing and customer data.

| What it does, in plain words | Done by today | Plan | Instead |
|---|---|---|---|
| Collects clicks and actions from the web, desktop and mobile apps | RudderStack | **Keep** | Same as today |
| Sends those actions on to other tools | RudderStack | **Keep** | Stop sending to Amplitude once it is switched off |
| Keeps the agreed list of what each action is called and what it carries (the "tracking plan") | RudderStack or Amplitude (assumed one of them) | **Keep in RudderStack** | Same list, kept in git, so every change is reviewed before release |
| Stores every action | Amplitude | **Replace** | Tables in BigQuery, filled by RudderStack |
| Knows that a phone and a laptop belong to one person ("identity stitching") | Amplitude, with RudderStack's identify call | **Replace** | Our own written rules in dbt, which we can test |
| Charts and breakdowns | Amplitude | **Replace** | A dashboard (BI) tool reading agreed metrics, plus AI assistants |
| Funnels, retention, cohorts | Amplitude | **Replace** | Each metric defined once in dbt, read by the dashboard tool and assistants alike |
| Shows one customer's history to support | Amplitude user lookup | **Replace (thin)** | One dashboard view, with personal data restricted |
| Combines product use with billing and sales data | Hard (Amplitude imports) | **New** | Easy: everything sits in the same warehouse |
| Lets AI assistants answer questions | Not possible on Amplitude data | **New** | Assistants read the same checked numbers through a read-only connection (an MCP server) |
| A/B tests, screen recordings, ad audiences (Experiment, session replay, Audiences) | Assumed unused (A4) | **Retire or ask** | If used: test analysis in the warehouse, a dedicated replay tool, audiences through RudderStack |

### How people and agents get reliable answers

In plain words: every number has one agreed definition, people and AI assistants read the same checked tables, and every answer says what it counted and how fresh the data is. Three rules make that work:

1. **One definition per metric, in code.** WAU, the funnel and retention are each defined once in MetricFlow, dbt's metrics engine, which writes the SQL for any slice; tested metric tables hold the same numbers and every build checks they agree ([0006](decisions/0006-metrics-layer-roadmap.md)). The BI tool and the agent read the tables today. Nobody, human or agent, writes their own WAU query.
2. **Agents read the metric tables first, the marts second.** Today the agent writes read-only SQL, and its skill sends it to the metric tables for official numbers. Questions the metrics do not cover run on the clean marts, and the answer must say it is off the official path ([0025](decisions/0025-reuse-existing-mcp-server.md)). A "query this metric" tool backed by MetricFlow is the next step.
3. **Every answer shows its working.** The agent cites the metric definition, the filters, the date range and the data freshness. A tested set of [golden questions](../agent/golden_questions.yml) catches regressions.

## 5. Alternatives

### Options considered

| Option | What it is | Pros | Cons | Verdict |
|---|---|---|---|---|
| **Keep Amplitude, import operational data into it** | Amplitude's warehouse imports / cohort syncs | No migration, PMs keep the UI | Keeps the cost and the inflexibility named in the brief; joins stay limited; agents can't reach it well | Rejected: does not fix the stated problem |
| **Switch to another event tool (Mixpanel, PostHog Cloud)** | Replace one closed store with another | Familiar UI, fast to start | Same silo problem; PostHog is better on SQL access but still a second copy of the data | Rejected as the core; PostHog worth noting if session replay is needed |
| **Self-hosted event analytics (PostHog self-hosted, ClickHouse + custom)** | Run the store ourselves | Cheapest per event at large scale | Someone has to run ClickHouse, upgrades, backups, on-call; for a team of one or two AEs this is the wrong trade | Rejected at this scale (A5, A6) |
| **Warehouse-native product analytics app (Mitzu, Kubit, etc.)** | Product analytics UI that queries our warehouse | PMs keep a funnel/retention UI with no copy of data | Another licence; still need the warehouse and models first | **Optional add-on** after cutover, only if PMs need click-through funnels the BI tool can't give |
| **Warehouse + dbt + semantic layer + BI + agent interface** | RudderStack writes to the warehouse; dbt models; metrics defined once; BI and agents read them | Joins with any data; one source of truth; agents get governed metrics; all managed services, nobody runs servers | Build work up front (6 to 8 weeks), then ongoing upkeep; small BigQuery costs (about $20 a month); PMs' point-and-click charts move to agents and dashboards (warehouse-native app if a PM trial shows the need) | **Chosen** |

### Warehouse

Hops already runs BigQuery on GCP ([context](context.md)), so that is the warehouse. ClickHouse only if sub-second interactive exploration over billions of events becomes a requirement. The prototype runs on DuckDB because it is free and local; the dbt project moves to BigQuery with an adapter change and a few function renames (mostly dates and aggregates).

### What we give up by choosing this

- PMs' drag-and-drop funnel and retention UI, until (if ever) a warehouse-native app is added.
- Amplitude's out-of-the-box identity merge: we own the logic, which is more work and also more control.
- Instant metric creation by clicks. A new governed metric is a pull request: reviewed, tested and defined once, which we see as a benefit. The real cost is a short wait for a new governed metric; ad hoc questions need no pull request, because they go through the BI tool and the agent's SQL tool.
- Real-time data: the default is hourly or daily builds. Fine for the stated use cases; ask (question 4).
- A build of about 6 to 8 weeks, then ongoing ownership, up to a day a week by a rough estimate ([estimates](estimates.md)).
- Storage and processing costs we did not have: BigQuery, about $20 a month at the assumed volume.

### Managed or self-hosted, part by part, and who runs it

<sub>In plain words: we rent every part as a service instead of running our own servers, because a data team of one or two can't also be on call for infrastructure.</sub>

| Part | Managed option | Self-hosted option | Our choice | Who runs it |
|---|---|---|---|---|
| Collecting app events | RudderStack Cloud (today) | RudderStack open source on our servers | Managed, as today | RudderStack; we own the tracking plan |
| Warehouse | BigQuery (Hops has it) | ClickHouse or Postgres on our servers | BigQuery | Google; we own datasets and access |
| Copying the app database (CDC) | Datastream (GCP), Fivetran | An open-source CDC tool on our own servers | Datastream, or what Hops already uses ([0021](decisions/other.md#0021-cdc-for-app-data)) | Google or the vendor; we watch freshness |
| Transformation and tests | dbt Cloud | dbt Core run by a scheduled GitHub Action | dbt Core in GitHub Actions; dbt Cloud if the team grows ([0014](decisions/other.md#0014-scheduled-dbt-builds-no-orchestrator-or-streaming)) | GitHub runs the job; the analytics engineer owns the code |
| Dashboards (BI) | Looker Studio, Looker, Metabase Cloud | Metabase or Superset on our servers | Whatever Hops already uses; otherwise Looker Studio to start (free, built for BigQuery) | The vendor; we own the metric tables it reads |
| Agent access (MCP) | Google's MCP tools for BigQuery | MCP Toolbox as our own small container | Google's tools if they support the controls we need; otherwise one Toolbox container ([0025](decisions/0025-reuse-existing-mcp-server.md)) | Google, or the analytics engineer for one stateless container |
| Scheduling | Cloud Composer (managed Airflow) | Airflow or Dagster on our servers | None: one scheduled job | Not needed |

Everything is managed. The one thing we might run ourselves is the agent's MCP container: it holds no data and keeps no state, so restarting it is the whole runbook. Ownership is one analytics engineer, about 20 percent of their time on upkeep once migrated ([estimates](estimates.md#4-people)). No servers to patch, no on-call beyond "the daily build failed", which pages the owner in working hours. Self-hosting only pays at a scale Hops does not have (billions of events a month) and would need a platform engineer on call; see [0002](decisions/0002-retire-amplitude-warehouse-centric.md).

## 6. Target architecture

See the diagram in the [README](../README.md#architecture). Orchestration is `dbt build` on a schedule in CI, with no Airflow until there is more than one pipeline ([0014](decisions/other.md#0014-scheduled-dbt-builds-no-orchestrator-or-streaming)).

## 7. Planted problems: built and described

The generator plants six problems, each with a test ([0026](decisions/other.md#0026-generator-shape-and-scope)). Production has more; this is how each is handled.

| Problem | Shows up as | Handled by | Built |
|---|---|---|---|
| Duplicate delivery | Same `id` twice (SDK retry) | staging dedupe on `id` | yes |
| Pre-signup anonymous browsing | Pages with only `anonymous_id`, then identify | identity map | yes |
| One user, many devices | Several `anonymous_id`s for one `user_id` | identity map | yes |
| Internal and test users | `@hops-internal` emails, test workspaces | `is_internal` flag, excluded from metrics | yes |
| Missing client event | Ad blockers drop about 10 percent of purchase events | paid comes from the billing table, not events; the gap is reported | yes |
| Refunded first top-up | Purchase then refund | "paid" rule ([0020](decisions/0020-metrics-for-credit-pricing.md)) | yes |
| Clock skew | Device clock off: `original_timestamp` wrong | corrected timestamp = `received_at - (sent_at - original_timestamp)`, RudderStack's own rule | described |
| Late events | Event arrives days later | incremental model with a three-day lookback window ([0030](decisions/0030-incremental-event-models.md)) | built (rule); no late events planted |
| Shared device | One `anonymous_id` identifies as two users | anonymous events go to the first user; flagged ([0007](decisions/0007-identity-stitching.md)) | described |
| Bots | Page-view bursts with no identify; some sign up for free credits | anonymous ones never become users; bots that sign up are flagged in `dim_users` and left out, like internal accounts | described |
| Event renamed | `Signed Up` becomes `signup_completed` | `event_aliases` seed ([0018](decisions/0018-event-changes-through-git.md)) | described |
| Email casing and whitespace | `Ana@X.com ` vs `ana@x.com` | normalised before joining the CRM | described |
| Credit edge cases | Expiry, non-USD, top-ups used over months | ledger rules and a currency seed ([0020](decisions/0020-metrics-for-credit-pricing.md)) | described |
| CDC updates and deletes | Email change, deleted user | current-state staging, delete handling ([0021](decisions/other.md#0021-cdc-for-app-data)) | described |

## 9. Checks before committing to the design

Run these against real data before signing up for anything or cancelling Amplitude:

1. **Usage audit**: list the Amplitude charts and features actually used in the last 90 days. Pass: every used capability has a home in section 4.
2. **PM check**: the two or three PMs who use Amplitude most try the BI tool for a week. Pass: they can do their routine work, or we know which warehouse-native app to add.
3. **Raw data audit**: turn on the RudderStack warehouse destination for two weeks. Pass: event volume within 2 percent of what Amplitude received, schema as expected.
4. **Identity check**: compare our stitched user count with Amplitude's for the same period. Pass: within 5 percent, and every gap explained by a rule.
5. **Parallel run**: four weeks of WAU, funnel and retention from both systems side by side. Pass: within 5 percent, differences explained. The same overlap weeks validate the Amplitude history exported before the contract ends ([0029](decisions/other.md#0029-keep-amplitudes-history)).
6. **Cost check**: monitor warehouse spend for loading and building on an ongoing basis, with a budget alert. Pass: it stays below the Amplitude cost by a margin worth the migration work.
7. **Agent check**: the golden questions answered correctly by an agent, plus five real questions from GTM, product and engineering staff. Pass: they trust the answers. This check never ends: answers can drift when the AI model, the data or the skill changes, so the saved questions are asked again after every change, and each wrong answer becomes a skill refinement and a new saved question.

The checks are grouped by purpose: people first (1 and 2), then the numbers against Amplitude (3 to 5), then the two that keep running after the switch (6 and 7). In time, the usage audit starts first and the PM trial runs once the dashboards exist.

The 2 and 5 percent pass marks are starting proposals, not calculations. Raw events get the tighter mark because both systems receive the same events; users and metrics get more room because each system matches devices to people in its own way. The final marks are agreed with Hops before the run, so nobody argues about the result afterwards.

## 11. What we deliberately skip

Named so the omission is a choice, not a gap. Each can be added if a requirement calls for it.

- Streaming and Airflow or Dagster: no stated need ([0014](decisions/other.md#0014-scheduled-dbt-builds-no-orchestrator-or-streaming)).
- A custom UI: the BI tool and the agent cover it.
- Reverse ETL, experimentation analysis, session replay: assumed unused (A4).
- LLM-in-the-loop evals: the golden questions test the data and the SQL an agent should write, not a live agent.
- Docker: `pip install -r requirements.txt` and `make demo` are enough.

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
| Robustness matters more than speed | [0026](decisions/other.md#0026-generator-shape-and-scope) | Add clock skew, late events and a rename to the generator (about 60 lines, three tests) |
| Real Hops data is available | [0026](decisions/other.md#0026-generator-shape-and-scope) | Validate against a trusted reference report; keep the key for edge cases |
| Hops wants a conversion rate for invited signups too | [0020](decisions/0020-metrics-for-credit-pricing.md) | A separate invited funnel (invite → active → team paid), never mixed into team-creator conversion |
| Most teams are large, or revenue is sales-led (A8) | [0026](decisions/other.md#0026-generator-shape-and-scope), [0027](decisions/0027-dbt-models-tested-against-answer-key.md) | Build a team-level model (`dim_teams`, a team funnel) instead of adding members to user-level tables |
| Hops has its own modelling standard, or a dashboard tool wants one wide table | [0027](decisions/0027-dbt-models-tested-against-answer-key.md) | Follow the standard; a wide table is a view on top of the two marts. Staging and intermediate models do not change |
| Enterprise customers require full data separation | [0022](decisions/0022-bigquery-native-access-controls.md) | Per-customer row access policies or datasets |
| A real-time product need (question 4) | [0003](decisions/other.md#0003-keep-rudderstack), [0014](decisions/other.md#0014-scheduled-dbt-builds-no-orchestrator-or-streaming) | A stream for that one use case, batch for the rest |
| Hops already relies on RudderStack Profiles | [0003](decisions/other.md#0003-keep-rudderstack), [0007](decisions/0007-identity-stitching.md) | Use Profiles, validated against our identity rules |
| The app supports account merges (question 7) | [0007](decisions/0007-identity-stitching.md) | Add a merge table from the app before stitching |
| Many shared devices (B2C) | [0007](decisions/0007-identity-stitching.md) | Don't backfill anonymous events to users |
| Hops already has a definition of active (question 3) | [0008](decisions/0008-definition-of-active.md) | Use theirs |
| Mostly sales-led deals | [0020](decisions/0020-metrics-for-credit-pricing.md), [0010](decisions/0010-third-metric-retention-by-channel.md) | Paid from CRM closed-won; channel from CRM lead source |
| Agents often misuse the tables | [0006](decisions/0006-metrics-layer-roadmap.md), [0025](decisions/0025-reuse-existing-mcp-server.md) | A "query this metric" tool backed by the MetricFlow definitions |
| Hops pays for dbt's platform | [0006](decisions/0006-metrics-layer-roadmap.md) | Its hosted semantic layer and MCP server serve the same definitions |
| Volume stays a few million events a month (A5) | [0030](decisions/0030-incremental-event-models.md) | Full rebuilds; drop the incremental config |
| Events often arrive more than 3 days late | [0030](decisions/0030-incremental-event-models.md) | A 7-day lookback |
| Hops wants every part in-house, servers included | [0002](decisions/0002-retire-amplitude-warehouse-centric.md) | Self-host RudderStack and the MCP container; keep BigQuery |
| Hops already relies on Looker's metric definitions | [0006](decisions/0006-metrics-layer-roadmap.md) | Define metrics in Looker and point the agent at them |
| Agent users need different access (support sees one customer, GTM sees all) | [0025](decisions/0025-reuse-existing-mcp-server.md) | One agent service account per role, with row access policies |
| Hops standardises on an agent platform with its own connector | [0025](decisions/0025-reuse-existing-mcp-server.md) | Expose the same metrics there |
| A broad, production-like build is expected | [0024](decisions/0024-scope-build-core-describe-rest.md) | Add CDC deletes, then CRM, then monitoring, in that order |
| Regulated data (question 5) | [0022](decisions/0022-bigquery-native-access-controls.md) | Column encryption, region-pinned storage, stricter audit |
| Amplitude contract above about $60k a year, or below about $8k (about 10M events a month on Plus) | [0016](decisions/other.md#0016-honest-estimates) | Above: payback within months. Below: argue on joins and agents, and cut scope |
| Many sources, several teams, or an on-call rota | [0017](decisions/0017-data-quality-gates-and-few-alerts.md) | Observability tool, per-owner alert routing, out-of-hours paging |
| No tracking plan culture, or one central instrumentation team | [0018](decisions/0018-event-changes-through-git.md) | No tracking plan: rely on the unknown-event report. Central team: block unplanned events |
| Card payments are recorded in a payment provider (for example Stripe), not the app database (A2) | [0021](decisions/other.md#0021-cdc-for-app-data) | Load the provider's data with a managed connector; the two `stg_billing__` models read from it; marts and metrics do not change. Compare it with the credit ledger |

The [README](../README.md) carries the rows most likely to change the design, highlighted the same way.

---

Prices for Amplitude, BigQuery and RudderStack are now in [estimates.md](estimates.md); ELT and BI tool prices are still unpriced. dbt-core 1.12.8 with dbt-duckdb 1.12.0 and dbt-metricflow 0.16.0 (pinned in `requirements.txt`) installs and builds cleanly, and CI runs `make test` on every pull request; the metrics are also defined in MetricFlow and checked against the metric tables on every build (0006). Main risk: the whole design rests on assumption A4 (Experiment, replay and Audiences unused); if they are used, scope grows.
