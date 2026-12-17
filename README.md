# Retiring Amplitude: product analytics in the warehouse, for people and agents

Answer to the [Analytics Engineer assignment](ASSIGNMENT.md). Terms are explained in everyday words in the [glossary](docs/glossary.md).

**Reading path, about ten minutes:**

1. The summary below.
2. [The three metrics](#the-three-metrics) and [if our assumptions are wrong](#if-our-assumptions-are-wrong).
3. The slides: [deck.pdf](docs/presentation/deck.pdf), or the five main decisions: [0002](docs/decisions/0002-retire-amplitude-warehouse-centric.md) (architecture), [0007](docs/decisions/0007-identity-stitching.md) (identity), [0020](docs/decisions/0020-metrics-for-credit-pricing.md) (paid and revenue), [0027](docs/decisions/0027-dbt-models-tested-against-answer-key.md) (tests) and [0025](docs/decisions/0025-reuse-existing-mcp-server.md) (agents).

Everything after the summary is reference. The full reasoning is in the [plan](docs/plan.md) and the [decision log](docs/decisions/README.md).

## Summary

*In plain words: move product data out of Amplitude into Hops' own database, next to billing and sales data, so people and AI assistants get the same checked numbers.*

- **Proposal.** Keep RudderStack for collection and point it at BigQuery, next to the app database with its credit ledger (copied in as changes happen, known as CDC) and the CRM. dbt models and tests everything; each metric is defined once in MetricFlow, dbt's metrics engine, and checked against tested metric tables. People read it through a BI tool, agents through a standard MCP server that can only see the metric tables and non-PII marts, guided by a short skill. Amplitude is switched off after a four-week parallel run ([0002](docs/decisions/0002-retire-amplitude-warehouse-centric.md), [0003](docs/decisions/other.md#0003-keep-rudderstack)).
- **Why.** The brief's three reasons. **Cost:** at the assumed 30 million events a month, break-even in year 1 because of the build, then about $21k a year saved even against Amplitude's cheapest public price. The saving follows event volume: break-even is near 10 million events a month ([estimates](docs/estimates.md#5-does-it-save-money)). **Joins:** it removes the join problem at the root. **Agents:** they get governed definitions instead of raw events. Every part is a managed service a team of one or two can own. It also fits how Hops works: it replaces bought tools with its own, and here Amplitude's logic becomes Hops' own tested code.
- **Prototype.** Synthetic RudderStack events and a credit ledger with six planted problems, dbt models for three metrics, tested against an answer key, the same metrics in MetricFlow, incremental event models, and an agent setup built from existing tools. `make demo` runs it from nothing in seconds.
- **The role.** An analytics engineer here is mostly an enabler: the person who keeps the context (definitions, rules, tests, the agent's skill) that people and AI agents rely on, so that analytics keeps telling the truth about the business as the product changes.

## Requirements and scope

| What it does today | Done by | Plan | Instead |
|---|---|---|---|
| Collects app actions and keeps the list of what each is called | RudderStack | **Keep** | Same; the list (tracking plan) is kept in git and reviewed |
| Stores every action | Amplitude | **Replace** | BigQuery, filled by RudderStack |
| Keeps years of event history | Amplitude | **Export once** | Downloaded before the contract ends into its own BigQuery dataset, checked in the parallel run ([0029](docs/decisions/other.md#0029-keep-amplitudes-history)) |
| Knows a phone and a laptop are one person | Amplitude | **Replace** | Our own tested rules in dbt ([0007](docs/decisions/0007-identity-stitching.md)) |
| Charts, funnels, retention, cohorts, support lookups | Amplitude | **Replace** | Metrics defined once in dbt, shown in a dashboard tool and through AI assistants. If PMs still need drag-and-drop funnels, a warehouse-native app (an Amplitude-style tool that reads our warehouse, no second copy of the data) is the named add-on |
| Combines product use with billing and sales | Hard today | **New** | Plain joins in one warehouse |
| Lets AI assistants answer questions | Not possible | **New** | A read-only MCP server over the checked tables, plus a skill ([0025](docs/decisions/0025-reuse-existing-mcp-server.md)) |
| A/B tests, screen recordings, ad audiences | Assumed unused | **Ask first** | The first question for Hops |

Full map: [plan section 4](docs/plan.md#4-requirements-and-scope-what-each-tool-does-today).

## Alternatives

We compared the usual ways to replace or work around Amplitude. Each tool is named because it is the best-known example of its kind, so a reader can map the option to something they know.

| Option | What it is | Why not |
|---|---|---|
| Keep Amplitude and import billing and CRM data into it | Amplitude can load extra data from other systems | Keeps the cost and the inflexibility; joins stay limited; agents can't query it well |
| Switch to Mixpanel or PostHog Cloud | Product analytics tools like Amplitude, run as a service. Mixpanel is its closest rival; PostHog also lets you query with SQL and adds session replay | Still a separate copy of the data, so the join problem remains |
| Self-host PostHog or ClickHouse | Run the analytics tool on our own servers. ClickHouse is a very fast open-source database for event data (PostHog runs on it) | Cheapest only at billions of events a month, and someone must run servers, upgrades, backups and on-call |
| A warehouse-native analytics app (Mitzu, Kubit) | Apps that draw Amplitude-style funnels and retention charts directly on our own warehouse, without copying the data | Another licence, and it still needs the warehouse and models first. **Named add-on: added if the PM trial shows PMs still need drag-and-drop funnels** |
| **Chosen: BigQuery + dbt + dashboards + agents** | Hops' own data warehouse, with dbt to turn raw data into checked tables | Build work up front (6 to 8 weeks), then ongoing upkeep for one owner; small BigQuery costs (about $20 a month); PMs' point-and-click charts move to AI assistants and dashboards, and a warehouse-native app is added if a PM trial shows the need. A new metric goes through review (a pull request), which we count as a benefit, not a loss |

**Managed or self-hosted, and who runs it.** Every part is a managed service (someone else runs the servers):

- **RudderStack Cloud** collects the app's events, as today.
- **BigQuery** stores everything; Hops already uses it.
- **Datastream**, Google Cloud's service for copying a database's changes into BigQuery, copies the app database. Named because it is the built-in option on Google Cloud, where Hops runs.
- **dbt Core**, the free version of dbt, runs on a schedule in **GitHub Actions**, GitHub's built-in way to run scripts on a timer, where the code already lives.
- **A hosted dashboard tool**: whatever Hops already uses; otherwise Looker Studio, Google's free dashboard tool built for BigQuery.
- **Google's MCP tools for BigQuery**, Google's ready-made connectors that let AI assistants query BigQuery.

The only thing we might run ourselves is one small MCP container (a self-run copy of Google's connector) that stores no data. One analytics engineer owns it all, up to a day a week once migrated (a rough estimate), half of it work the role does anyway, with no servers to patch. The part-by-part table is in [0002](docs/decisions/0002-retire-amplitude-warehouse-centric.md) and [plan section 5](docs/plan.md#5-alternatives).

## Architecture

*In plain words: app actions, app data and sales data all land in one database; dbt cleans and checks them in steps (raw, then cleaned, then working steps, then tidy tables, then finished numbers); dashboards and AI assistants read only the finished, checked tables.*

```mermaid
flowchart LR
    subgraph BQ[BigQuery, built by dbt on a schedule]
        RAW[raw] --> STG[staging<br/>dedupe, PII dropped] --> INT[intermediate<br/>identity map, first touch,<br/>credits valued] --> MARTS[marts<br/>dim_users, fct_events] --> METRICS[metrics<br/>WAU, funnel, retention,<br/>defined in MetricFlow]
    end
    SDK[Web, desktop, mobile SDKs] --> RS[RudderStack<br/>tracking plan in git]
    RS -->|warehouse destination| RAW
    RS -. until cutover .-> AMP[Amplitude<br/>retired after a 4-week parallel run]
    APP[(App DB: users, teams,<br/>credit ledger)] -->|CDC| RAW
    CRM[(CRM)] -->|ELT| RAW
    METRICS --> BI[BI tool, for people]
    METRICS --> MCP[MCP server, read-only,<br/>+ analytics skill, for agents]
    MARTS --> MCP
```

The prototype is a small, free copy of the production design that runs on a laptop:

| Production | Prototype in this repo |
|---|---|
| BigQuery, dbt on a schedule in CI | DuckDB, a small free database that runs on a laptop, so anyone can run the prototype without a cloud account; same dbt project ([0005](docs/decisions/other.md#0005-prototype-on-duckdb-and-dbt)) |
| RudderStack warehouse tables, CDC from the app DB | [`generator/`](generator/README.md): same schemas, seeded, with an answer key ([0026](docs/decisions/other.md#0026-generator-shape-and-scope)) |
| An agent login (service account) that Google's permission system (IAM) limits to the `metrics` and `marts` tables | `data/agent.duckdb` holding only those tables, written after every test passes |
| Google's MCP tools for BigQuery | `mcp-server-motherduck`, a free, ready-made connector that lets an AI assistant query a DuckDB file, made by the company behind DuckDB's cloud service. Read-only, file access off ([0025](docs/decisions/0025-reuse-existing-mcp-server.md)) |

## Model lineage

*In plain words: each box is one dbt model (a saved SQL query that builds one table). Arrows show what feeds what. Staging tidies raw tables one-for-one, intermediate does the hard working steps (who is who, where they came from, what credits are worth), marts are the clean business tables, a small star schema (one row per event in `fct_events`, one row per user in `dim_users`), and metrics are the finished numbers people and agents read. dbt works this graph out itself from the `ref()` calls in the SQL.*

```mermaid
flowchart LR
    subgraph SRC[raw sources + seeds]
        r1[(rudderstack: identifies, tracks, pages)]
        r2[(app: users, teams)]
        r3[(billing: credit_ledger, credit_purchases)]
        s1[/seeds: channel_mapping, event_catalog/]
    end
    r1 --> stg_rs[stg_rudderstack__*<br/>identifies, tracks, pages]
    r2 --> stg_app[stg_app__users, stg_app__teams]
    r3 --> stg_bill[stg_billing__credit_ledger,<br/>stg_billing__credit_purchases]
    stg_rs --> int_identity_map
    stg_rs --> int_first_touch
    int_identity_map --> int_first_touch
    s1 --> int_first_touch
    stg_bill --> int_consumption_valued
    stg_app --> int_weeks
    stg_rs --> fct_events
    int_identity_map --> fct_events
    s1 --> fct_events
    stg_app --> dim_users
    stg_bill --> dim_users
    fct_events --> dim_users
    int_consumption_valued --> dim_users
    int_first_touch --> dim_users
    fct_events --> metric_wau
    dim_users --> metric_wau
    int_weeks --> metric_wau
    dim_users --> metric_signup_funnel
    int_weeks --> metric_signup_funnel
    dim_users --> metric_retention_by_channel
    int_weeks --> metric_retention_by_channel
    s1 --> metric_retention_by_channel
    classDef amp fill:#FBE3B0,stroke:#14213D
    class stg_rs,int_identity_map,int_first_touch,fct_events amp
    classDef both fill:#CDEBE6,stroke:#14213D
    class dim_users,metric_wau,metric_signup_funnel,metric_retention_by_channel both
    classDef other fill:#FFFFFF,stroke:#14213D
    class stg_app,stg_bill,int_consumption_valued,int_weeks other
    style SRC fill:#F4F4F4,stroke:#999999
```

**Legend:** 🟨 was in Amplitude · 🟩 now combined

Yellow boxes are the event path, what Amplitude did: take in events, merge a person's devices into one user, and find where they came from. Plain boxes are app and billing data: it always existed, but was never joined with the events. Green boxes are where the two meet: `dim_users` joins events with billing, and the metrics are the charts Amplitude drew, now joined with what people actually paid.

**What each model is, in one line** (built by dbt: the RudderStack staging models and `fct_events` are incremental, so each run handles only the last few days of events ([0030](docs/decisions/0030-incremental-event-models.md)); the other staging models are views and the rest are tables; the two seeds are small CSV files dbt loads as tables):

| Model | Layer | What it is, in plain words |
|---|---|---|
| `stg_rudderstack__tracks` | staging | Every product event (a user clicked, ran something). Duplicates from delivery retries removed. |
| `stg_rudderstack__pages` | staging | Every page view on the website or app, duplicates removed. Shows where visitors came from (UTM tags, referrer). |
| `stg_rudderstack__identifies` | staging | The moments a browser or device was linked to a signed-in user. Email and names are dropped here (PII). |
| `stg_app__users` | staging | The list of signed-up users and when they signed up. Only the email domain is kept, not the address. |
| `stg_app__teams` | staging | The teams (the paying unit) and whether each is a test team. |
| `stg_billing__credit_purchases` | staging | Successful credit top-ups and refunds: the source of truth for "paid" and revenue. |
| `stg_billing__credit_ledger` | staging | Every credit movement per team: free grants, purchases, usage, refunds. |
| `int_identity_map` | intermediate | Links each device to its user, so browsing before signup counts for the right person. |
| `int_first_touch` | intermediate | Each user's first page view and the channel it came from (paid search, organic search, partner, invite or direct). |
| `int_consumption_valued` | intermediate | Each use of credits priced at what the team paid for those credits (oldest credits first, free ones at $0). |
| `int_weeks` | intermediate | A calendar of weeks, so weeks with nobody in them still show as zero. |
| `fct_events` | mart | One clean row per event, tied to a user and flagged as meaningful, key action or milestone (signup and purchase). |
| `dim_users` | mart | One row per user with every fact the metrics need: channel, internal or not, key action, paid, retained, revenue. |
| `metric_wau` | metric | Weekly active users: people with a meaningful action each week. |
| `metric_signup_funnel` | metric | Per signup week: how many signed up, did a key action, then paid. |
| `metric_retention_by_channel` | metric | Per signup week and channel: who is still active in week 4, who paid, and the revenue. |
| `metricflow_time_spine` | semantic | A calendar of days that MetricFlow needs to roll days up into weeks and months. |
| `channel_mapping` (seed) | seed | Rules that turn UTM tags and referrer sites into a channel name. |
| `event_catalog` (seed) | seed | The list of event names and which count as meaningful, key action or milestone (signup and purchase). |

For the interactive version, dbt has a built-in viewer: `dbt docs generate` then `dbt docs serve` (run inside `dbt/`) opens a clickable lineage graph in the browser, with the column descriptions and tests. It is the same graph, drawn by dbt itself, so it never goes stale; the diagram above is a copy for reading on GitHub. dbt's graph also shows the AI agent as a consumer (an exposure, [exposures.yml](dbt/models/exposures.yml)), so you can see every model it depends on.

**The metrics in MetricFlow** ([_semantic.yml](dbt/models/semantic/_semantic.yml), [0006](docs/decisions/0006-metrics-layer-roadmap.md)): each metric is defined once in YAML, on `fct_events` and `dim_users`, and MetricFlow writes the SQL for any breakdown. Per-user rules with dates in them (key action within 14 days, active on days 22 to 28) stay in SQL in `dim_users`; MetricFlow counts and divides them. Every build checks that MetricFlow gives exactly the numbers of the three tested metric tables, and that active users split by channel add back up to the tested weekly totals.

## Run it

Step-by-step Mac setup, and what a good run looks like: [docs/presentation/demo-setup.md](docs/presentation/demo-setup.md). Needs Python 3.10+ and `make`. The agent part also needs [uv](https://docs.astral.sh/uv/), a Python tool installer that downloads and starts the connector.

```sh
pip install -r requirements.txt
make demo    # generate data, dbt build with its 55 tests, MetricFlow check, the agent's database, the golden questions, a MetricFlow slice
make test    # also: the generator's tests, and an incremental load in two parts that must give the same answers
make view    # browse every model's table in DuckDB's built-in viewer, read-only (stop it before the next make demo)
cd dbt && DBT_PROFILES_DIR=. mf query --metrics active_users --group-by metric_time__month,user__channel   # any slice
```

Tool versions are pinned in `requirements.txt`. GitHub Actions (GitHub's built-in way to run scripts) runs `make test` on every pull request ([workflow](.github/workflows/ci.yml)), so a change that breaks a number or a test can't be merged unnoticed. In production the same job runs on a schedule against BigQuery ([0014](docs/decisions/other.md#0014-scheduled-dbt-builds-no-orchestrator-or-streaming)).

To ask questions yourself, open [Claude Code](https://claude.com/claude-code), Anthropic's AI assistant for the terminal, in this folder after `make demo`. It plays the agent that a GTM or product person would ask. It picks up the read-only MCP server from [`.mcp.json`](.mcp.json) and the skill [`agent/SKILL.md`](agent/SKILL.md) (linked from `.claude/skills/`). Try "Which acquisition channel brings users who stay?" Any other MCP client can use the same server command.

## The three metrics

*In plain words: how many people use Hops each week; how many sign up, try the AI and pay; and which marketing sources bring people who stay and spend.*

| Metric | Definition (decision) | Answer from the prototype | Where it lives |
|---|---|---|---|
| Weekly active users | A stitched, non-internal user with at least one meaningful action (message, doc edit, agent or skill run, invite) in the ISO week, UTC. Logins and page views don't count ([0008](docs/decisions/0008-definition-of-active.md)) | 196 in the week of 20 April 2026 (218 if logins count) | [`metric_wau`](dbt/models/metrics/metric_wau.sql) |
| Signup → first AI action → paid | Two kinds of signup, from the app table: team-creator (starts a new team) and invited (joins an existing team). The funnel follows team-creator signups, because paying is a team fact; first agent or skill run within 14 days; team's first credit top-up not refunded within 14 days, within 30 days of signup, from the billing table ([0020](docs/decisions/0020-metrics-for-credit-pricing.md)) | 614 signups (503 team-creator, 111 invited); 503 → 105 (20.9%) → 41 (8.2%) for complete cohorts; recent cohorts flagged incomplete | [`metric_signup_funnel`](dbt/models/metrics/metric_signup_funnel.sql) |
| Week-4 retention and revenue by channel (our choice) | Team-creator signups; channel from the first page view across all of a user's devices (invite links are tagged, so invited signups get their own channel, `invite`, and are left out); retained = active on days 22 to 28; in the first 30 days, bookings = top-up cash minus refunds, and usage revenue ("Revenue (credits used)" on the slides) = credits consumed × price paid ([0010](docs/decisions/0010-third-metric-retention-by-channel.md)) | Partner 25.4%, direct 17.7%, organic 13.5%, paid search 10.0%. The ranking is planted by the generator; the point is that the pipeline recovers it | [`metric_retention_by_channel`](dbt/models/metrics/metric_retention_by_channel.sql) |

**Metric card.** What each metric is for, and what it can't tell you.

| Metric | Question and decision | Edge cases handled | Limits to say out loud | How it is checked |
|---|---|---|---|---|
| WAU | Is the product used each week? Product and GTM health | Logins don't count (strict 196 vs broad 218); internal users removed; devices stitched | Changes if Hops' own definition of active differs; UTC weeks | Diffed week by week with the answer key; production: parallel run with Amplitude |
| Funnel | Do signups reach AI and pay? Onboarding and pricing work | Incomplete cohorts flagged, not shown as 0%; refunded top-ups don't count; paid from the billing table, not events; payers without an AI action counted apart; invited signups reported apart, so a team's payment counts once | Conversion is per new team; invited signups have no conversion rate of their own yet | Diffed per cohort and per user; production: paid users reconciled to billing |
| Retention by channel | Which channels bring users who stay and spend? Marketing budget | First touch across devices; small cells (under 20) flagged; rates as sum then divide | First touch over-credits awareness channels; synthetic ranking is planted | Diffed per cohort and channel, and every page view's owner checked |

**Matching anonymous and signed-in users:** every device id that ever identified as a user belongs to that user, and that device's earlier anonymous events are credited to them, so first touch on a phone counts for a signup on a laptop ([0007](docs/decisions/0007-identity-stitching.md)). A device here means one browser or app install. Matching drives the channel metric; for weekly active users it is a safeguard for events that arrive without a user id. Real identity data is messy (cleared cookies, shared browsers, late sign-ins, account merges); [0007](docs/decisions/0007-identity-stitching.md) lists each problem and what we do about it.

**How we know the numbers are right:** the generator simulates a clean world, writes the true answers, then adds the mess (duplicates, anonymous browsing, two devices, internal users, dropped purchase events, refunds). dbt tests diff every user and every metric with that key in both directions, and each planted problem has a test that fails if its rule is removed ([0027](docs/decisions/0027-dbt-models-tested-against-answer-key.md)). One gap: taking device matching out of the event table fails no test, because every product event in this data already carries a user id. The channel tests catch it where it matters, and on real data the parallel run covers it. On real data these become reconciliations against billing and the app database plus the Amplitude parallel run ([plan section 9](docs/plan.md#9-checks-before-committing-to-the-design)).

**How agents get reliable answers:** the agent sees only tested tables, read-only. The skill says which table answers what and how to state caveats. Six [golden questions](agent/golden_questions.yml) pin the numbers and the rules as SQL with known answers, on every build, and each prints the dbt model it reads, so an answer can be followed back through the lineage. No AI runs in those tests. The agent itself was tested by asking it four plain questions through Claude Code, with its own file and command tools off ([answers](docs/presentation/agent-answers.txt)). Three were right the first time. "How many teams have paid us?" opened with 64, the teams that paid within 30 days of signup, and kept the right number, 69, in a caveat further down, because the skill defined "paid" only that way. One added line in the skill fixed it ([pull request 72](https://github.com/omer-t/hops-ae-assignment/pull/72)): the answer now opens with 69 and gives 64 beside it. A general rule followed ([pull request 75](https://github.com/omer-t/hops-ae-assignment/pull/75)): when a question leaves something out, the agent says which reading it chose and gives the other number. The golden questions could not catch this, because they test the tables, not how the agent reads a question. Asking the live agent is [check 6](docs/plan.md#9-checks-before-committing-to-the-design), repeated after every change to the skill, the data or the AI model. One golden question is a planted wrong answer (the same 64 by chance, a different cause): counting `credits_purchased` events says 64 teams paid; the billing table says 69, because ad blockers drop some events and refunded top-ups still fire one. A second: mixing invited signups into the conversion base gives 10.3% instead of 8.2%, because invited signups inflate the base and their team's payment is counted again.

## Ongoing ownership

*In plain words: one person looks after it, up to a day a week by a rough estimate; automatic checks raise the alarm before anyone sees a wrong number, changes to tracking are reviewed first, and personal data is locked down.*

| Topic | What we do | Decision |
|---|---|---|
| Data quality and monitoring | Checks in every build: freshness, keys, business rules, reconciliation to billing, daily volume per event. dbt skips everything downstream of a failed test; on BigQuery the build writes to a draft dataset that is copied over only if every check passes, so readers keep yesterday's good data. One alert channel, one owner | [0017](docs/decisions/0017-data-quality-gates-and-few-alerts.md) |
| Schema and event changes | Tracking plan in git, reviewed; renames through an alias table; unknown events kept out of metrics and reported daily; contracts on marts so a breaking change fails in CI; a new property is never invented for old events, and a changed model is rebuilt with a full refresh | [0018](docs/decisions/0018-event-changes-through-git.md) |
| Sensitive-data access | No message or document text collected; personal data dropped in staging; BigQuery roles, masking and row rules; agents see only metrics and non-PII marts; audit logs; EU region | [0022](docs/decisions/0022-bigquery-native-access-controls.md) |
| App data and deletes | Copied by CDC; deletions honoured, published totals kept | [0021](docs/decisions/other.md#0021-cdc-for-app-data) |
| Event volume and cost | Event models are incremental: each run reads three days, partitioned by day on BigQuery; a device that signs in late has its earlier events re-stitched | [0030](docs/decisions/0030-incremental-event-models.md) |

**Main failure risks and how we detect them** (all 13 in [operations.md](docs/operations.md#4-main-failure-risks-and-how-we-detect-them)):

| Risk | Detected by |
|---|---|
| An app release stops sending an event, or renames it | Daily count per event against the same weekday's median; new-event report |
| The RudderStack sync stalls | Freshness check: warn at 6 hours, error at 24 |
| Ad blockers drop client events | Signup events reconciled with the app's users table; paid always from billing |
| An identity bug merges or splits people | Stitched users compared with app users |
| An agent gives a wrong answer | Golden questions pin the right numbers on every build; the agent's query log; a live agent test is check 6 |

In the prototype, the build tests, the unknown-event warning, CI on every pull request and the agent's publish-on-pass database are built; the rest is described.

## Where each part of the brief is answered

| Brief | Where |
|---|---|
| Requirements and scope: what each tool does, what to replace or retire | [Plan section 4](docs/plan.md#4-requirements-and-scope-what-each-tool-does-today) |
| Alternatives, what we give up, who runs it | [Plan section 5](docs/plan.md#5-alternatives), [0002](docs/decisions/0002-retire-amplitude-warehouse-centric.md) |
| Assumptions and questions for Hops | [Plan sections 2 and 3](docs/plan.md#2-assumptions-to-state-in-the-hand-in), [what we know about Hops](docs/context.md) |
| Checks before committing to the design | [Plan section 9](docs/plan.md#9-checks-before-committing-to-the-design) |
| Estimates and how we got them | [estimates.md](docs/estimates.md) |
| Data quality, schema changes, sensitive data, failure risks | [operations.md](docs/operations.md), [0017](docs/decisions/0017-data-quality-gates-and-few-alerts.md), [0018](docs/decisions/0018-event-changes-through-git.md), [0022](docs/decisions/0022-bigquery-native-access-controls.md) |
| Built versus only described | [Plan section 0](docs/plan.md#0-scope-and-budget), [0024](docs/decisions/0024-scope-build-core-describe-rest.md) |

## If our assumptions are wrong

> [!IMPORTANT]
> **Every choice above rests on assumptions we could not check. These are the ones that would change the design, and what we would choose instead.** The questions in [plan section 3](docs/plan.md#3-questions-for-hops) and the checks in section 9 are how we would find out. The full table is in [plan section 14](docs/plan.md#14-if-our-assumptions-are-wrong); each decision record has its own.

| If instead... | Decision | Best choice then |
|---|---|---|
| Amplitude Experiment or Audiences are heavily used | [0002](docs/decisions/0002-retire-amplitude-warehouse-centric.md) | Same warehouse plan for analytics; migrate experiments separately |
| Nobody can own dbt and a warehouse | [0002](docs/decisions/0002-retire-amplitude-warehouse-centric.md) | PostHog Cloud with its warehouse sync for billing and CRM |
| **PMs depend daily on point-and-click funnels** | [0002](docs/decisions/0002-retire-amplitude-warehouse-centric.md) | Add a warehouse-native analytics app from day one |
| Finance defines MRR as top-up bookings, not credits consumed | [0020](docs/decisions/0020-metrics-for-credit-pricing.md) | Bookings as MRR, usage revenue as a health metric |
| Most revenue is sales-led enterprise contracts | [0020](docs/decisions/0020-metrics-for-credit-pricing.md), [0010](docs/decisions/0010-third-metric-retention-by-channel.md) | Contract MRR and CRM closed-won as "paid"; channel from CRM lead source |
| Hops wants a conversion rate for invited signups too | [0020](docs/decisions/0020-metrics-for-credit-pricing.md) | A separate invited funnel (invite → active → team paid), never mixed into team-creator conversion |
| Most teams are large, or revenue is sales-led | [0026](docs/decisions/other.md#0026-generator-shape-and-scope), [0027](docs/decisions/0027-dbt-models-tested-against-answer-key.md) | Build a team-level model (`dim_teams`, a team funnel) instead of adding members to user-level tables |
| Hops already has a definition of active | [0008](docs/decisions/0008-definition-of-active.md) | Use theirs |
| Many shared devices | [0007](docs/decisions/0007-identity-stitching.md) | Don't credit anonymous events to the later user |
| Free-credit abuse is the bigger problem | [0010](docs/decisions/0010-third-metric-retention-by-channel.md) | Third metric becomes free-credit abuse rate |
| **Agents often misuse the tables** | [0006](docs/decisions/0006-metrics-layer-roadmap.md), [0025](docs/decisions/0025-reuse-existing-mcp-server.md) | Give the agent a "query this metric" tool backed by the MetricFlow definitions. Already in Looker: define metrics there |
| Volume stays a few million events a month, or events arrive more than 3 days late | [0030](docs/decisions/0030-incremental-event-models.md) | Small: full rebuilds. Late: a 7-day lookback |
| Hops wants every part in-house, servers included | [0002](docs/decisions/0002-retire-amplitude-warehouse-centric.md) | Self-host RudderStack and the MCP container; keep BigQuery |
| Agent users need different access (support versus GTM) | [0025](docs/decisions/0025-reuse-existing-mcp-server.md) | One agent service account per role, with row access policies |
| Amplitude costs above about $60k a year, or below about $8k (about 10M events a month on Plus) | [0016](docs/decisions/other.md#0016-honest-estimates) | Above: payback within months. Below: argue on joins and agents, and cut scope |
| A real-time product need | [0014](docs/decisions/other.md#0014-scheduled-dbt-builds-no-orchestrator-or-streaming) | A stream for that one use case, batch for the rest |
| Card payments are recorded in a payment provider (for example Stripe), not the app database | [0021](docs/decisions/other.md#0021-cdc-for-app-data) | Load the provider's data with a managed connector; the two `stg_billing__` models read from it; marts and metrics do not change. Compare it with the credit ledger |

## Known limits

- **Team sizes are assumed.** About a fifth of teams (150 of 791) have 2 to 5 people, 228 invited signups in all. There is no Hops figure behind this share; "How big are your teams?" is a question for Hops. Paid and revenue are team facts, credited once, to the person who created the team: an invited signup is never a paying user, and revenue is not counted twice. The answer key and a dbt test check this. If most teams are large, or revenue is sales-led, a team-level model (`dim_teams`, a team funnel) is the better design ([0026](docs/decisions/other.md#0026-generator-shape-and-scope)).
- **Channel effects are planted.** The generator sets each channel's signup and AI-use rates, so metric 3 shows the pipeline recovering a known effect, not an insight about Hops.
- **The prototype runs on DuckDB.** Moving to BigQuery is about ten function renames (dates, conditional counts, `arg_min`) ([0005](docs/decisions/other.md#0005-prototype-on-duckdb-and-dbt)); the event models are already incremental, with BigQuery's partitioning set in their config. The port has not been run.
- **No shared device in the synthetic data.** The rule for a device used by two people is written and the device is flagged, but the rule is not exercised ([0007](docs/decisions/0007-identity-stitching.md)).

## What is not built

By choice, to keep the prototype small enough to understand fully ([0024](docs/decisions/0024-scope-build-core-describe-rest.md)): clock skew, bots, event renames, CDC deletes, CRM and enterprise deals, a monthly MRR table and churn, BigQuery access controls, monitoring and a live LLM evaluation. Each has its production approach in a decision record or [operations.md](docs/operations.md).
