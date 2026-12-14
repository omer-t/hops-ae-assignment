# Retiring Amplitude: product analytics in the warehouse, for people and agents

Answer to the [Analytics Engineer assignment](ASSIGNMENT.md). Interview slides and demo plan: [docs/presentation](docs/presentation/README.md). The full reasoning is in the [plan](docs/plan.md) and the [decision log](docs/decisions/README.md); this page is the short version. Terms are explained in everyday words in the [glossary](docs/glossary.md).

## Summary

- **Proposal.** Keep RudderStack for collection and point it at BigQuery, next to the app database (credit ledger, by CDC) and the CRM. dbt models and tests everything; each metric is defined once in a dbt model. People read it through a BI tool, agents through a standard MCP server that can only see the metric tables and non-PII marts, guided by a short skill. Amplitude is switched off after a four-week parallel run ([0002](docs/decisions/0002-retire-amplitude-warehouse-centric.md), [0003](docs/decisions/other.md#0003-keep-rudderstack)).
- **Why.** It removes the join problem at the root, gives agents governed definitions instead of raw events, and every part is a managed service a team of one or two can own. It is **not** clearly cheaper at Hops' likely size; we say so and show the arithmetic ([estimates](docs/estimates.md#5-does-it-save-money-an-honest-answer)).
- **Prototype.** Synthetic RudderStack events and a credit ledger with six planted problems, dbt models for three metrics, tested against an answer key, and an agent setup built from existing tools. `make demo` runs it from nothing in seconds.

## Architecture

```mermaid
flowchart LR
    subgraph BQ[BigQuery, built by dbt on a schedule]
        RAW[raw] --> STG[staging<br/>dedupe, PII dropped] --> INT[intermediate<br/>identity map, first touch,<br/>credits valued] --> MARTS[marts<br/>dim_users, fct_events] --> METRICS[metrics<br/>WAU, funnel, retention]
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

| Production | Prototype in this repo |
|---|---|
| BigQuery, dbt on a schedule in CI | DuckDB file, `dbt build` ([0005](docs/decisions/other.md#0005-prototype-on-duckdb-and-dbt)) |
| RudderStack warehouse tables, CDC from the app DB | [`generator/`](generator/README.md): same schemas, seeded, with an answer key ([0026](docs/decisions/other.md#0026-generator-shape-and-scope)) |
| Agent service account limited by IAM to `metrics` and `marts` | `data/agent.duckdb` holding only those tables, written after every test passes |
| Google's MCP tools for BigQuery | Open-source `mcp-server-motherduck`, read-only, file access off ([0025](docs/decisions/0025-reuse-existing-mcp-server.md)) |

## Run it

Needs Python 3.10+ and `make`; [uv](https://docs.astral.sh/uv/) only for the agent.

```sh
pip install -r requirements.txt
make demo    # generate data, dbt build with its 53 tests, write the agent's database, run the golden questions
```

To ask questions yourself, open [Claude Code](https://claude.com/claude-code) in this folder after `make demo`. It picks up the read-only MCP server from [`.mcp.json`](.mcp.json) and the skill [`agent/SKILL.md`](agent/SKILL.md) (linked from `.claude/skills/`). Try "Which acquisition channel brings users who stay?" Any other MCP client can use the same server command.

## The three metrics

| Metric | Definition (decision) | Answer from the prototype | Where it lives |
|---|---|---|---|
| Weekly active users | A stitched, non-internal user with at least one meaningful action (message, doc edit, agent or skill run, invite) in the ISO week, UTC. Logins and page views don't count ([0008](docs/decisions/0008-definition-of-active.md)) | 118 in the week of 20 April 2026 (137 if logins count) | [`metric_wau`](dbt/models/metrics/metric_wau.sql) |
| Signup → first AI action → paid | Signup from the app table; first agent or skill run within 14 days; team's first credit top-up not refunded within 14 days, within 30 days of signup, from the ledger ([0020](docs/decisions/0020-metrics-for-credit-pricing.md)) | 503 → 105 (20.9%) → 34 (6.8%) for complete cohorts; recent cohorts flagged incomplete | [`metric_signup_funnel`](dbt/models/metrics/metric_signup_funnel.sql) |
| Week-4 retention and revenue by channel (our choice) | Channel from the first page view across all of a user's devices; retained = active on days 22 to 28; usage revenue = credits consumed × price paid ([0010](docs/decisions/0010-third-metric-retention-by-channel.md)) | Partner 25.4%, direct 17.7%, organic 13.5%, paid search 10.0%. The ranking is planted by the generator; the point is that the pipeline recovers it | [`metric_retention_by_channel`](dbt/models/metrics/metric_retention_by_channel.sql) |

**Metric card.** What each metric is for, and what it can't tell you.

| Metric | Question and decision | Edge cases handled | Limits to say out loud | How it is checked |
|---|---|---|---|---|
| WAU | Is the product used each week? Product and GTM health | Logins don't count (strict 118 vs broad 137); internal users removed; devices stitched | Changes if Hops' own definition of active differs; UTC weeks | Diffed week by week with the answer key; production: parallel run with Amplitude |
| Funnel | Do signups reach AI and pay? Onboarding and pricing work | Incomplete cohorts flagged, not shown as 0%; refunded top-ups don't count; paid from the ledger, not events; payers without an AI action counted apart | Paid is a team fact, tested only with one-member teams | Diffed per cohort and per user; production: paid users reconciled to billing |
| Retention by channel | Which channels bring users who stay and spend? Marketing budget | First touch across devices; small cells (under 20) flagged; rates as sum then divide | First touch over-credits awareness channels; synthetic ranking is planted | Diffed per cohort and channel, and every page view's owner checked |

**Matching anonymous and signed-in users:** every device id that ever identified as a user belongs to that user, and that device's earlier anonymous events are credited to them, so first touch on a phone counts for a signup on a laptop ([0007](docs/decisions/0007-identity-stitching.md)).

**How we know the numbers are right:** the generator simulates a clean world, writes the true answers, then adds the mess (duplicates, anonymous browsing, two devices, internal users, dropped purchase events, refunds). dbt tests diff every user and every metric with that key in both directions, and each planted problem has a test that fails if its rule is removed ([0027](docs/decisions/0027-dbt-models-tested-against-answer-key.md)). On real data these become reconciliations against billing and the app database plus the Amplitude parallel run ([plan section 9](docs/plan.md#9-checks-before-committing-to-the-design)).

**How agents get reliable answers:** the agent sees only tested tables, read-only. The skill says which table answers what and how to state caveats. Five [golden questions](agent/golden_questions.yml) with known answers run on every build. One is a planted wrong answer: counting `credits_purchased` events says 57 teams paid; the ledger says 61, because ad blockers drop some events and refunded top-ups still fire one.

## Where each part of the brief is answered

| Brief | Where |
|---|---|
| Requirements and scope: what each tool does, what to replace or retire | [Plan section 4](docs/plan.md#4-requirements-and-scope-what-each-tool-does-today) |
| Alternatives, what we give up, who runs it | [Plan section 5](docs/plan.md#5-alternatives), [0002](docs/decisions/0002-retire-amplitude-warehouse-centric.md) |
| Assumptions and questions for Hops | [Plan sections 2 and 3](docs/plan.md#2-assumptions-to-state-in-the-hand-in), [what we know about Hops](docs/context.md) |
| Checks before committing to the design | [Plan section 9](docs/plan.md#9-checks-before-committing-to-the-design) |
| Estimates and how we got them | [estimates.md](docs/estimates.md) |
| Data quality, schema changes, sensitive data, failure risks | [operations.md](docs/operations.md), [0017](docs/decisions/other.md#0017-data-quality-gates-and-few-alerts), [0018](docs/decisions/other.md#0018-event-changes-through-git), [0022](docs/decisions/other.md#0022-bigquery-native-access-controls) |
| Built versus only described | [Plan section 0](docs/plan.md#0-scope-and-budget), [0024](docs/decisions/0024-scope-build-core-describe-rest.md) |

## If our assumptions are wrong

> [!IMPORTANT]
> **Every choice above rests on assumptions we could not check. These are the ones that would change the design, and what we would choose instead.** The questions in [plan section 3](docs/plan.md#3-questions-for-hops) and the checks in section 9 are how we would find out. The full table is in [plan section 14](docs/plan.md#14-if-our-assumptions-are-wrong); each decision record has its own.

| If instead... | Decision | Best choice then |
|---|---|---|
| Amplitude Experiment or Audiences are heavily used | [0002](docs/decisions/0002-retire-amplitude-warehouse-centric.md) | Same warehouse plan for analytics; migrate experiments separately |
| Nobody can own dbt and a warehouse | [0002](docs/decisions/0002-retire-amplitude-warehouse-centric.md) | PostHog Cloud with its warehouse sync for billing and CRM |
| PMs depend daily on point-and-click funnels | [0002](docs/decisions/0002-retire-amplitude-warehouse-centric.md) | Add a warehouse-native analytics app from day one |
| Finance defines MRR as top-up bookings, not credits consumed | [0020](docs/decisions/0020-metrics-for-credit-pricing.md) | Bookings as MRR, usage revenue as a health metric |
| Most revenue is sales-led enterprise contracts | [0020](docs/decisions/0020-metrics-for-credit-pricing.md), [0010](docs/decisions/0010-third-metric-retention-by-channel.md) | Contract MRR and CRM closed-won as "paid"; channel from CRM lead source |
| Teams have many members | [0027](docs/decisions/0027-dbt-models-tested-against-answer-key.md) | Add `dim_teams`, so a team's top-up is not counted once per member |
| Hops already has a definition of active | [0008](docs/decisions/0008-definition-of-active.md) | Use theirs |
| Many shared devices | [0007](docs/decisions/0007-identity-stitching.md) | Don't credit anonymous events to the later user |
| Free-credit abuse is the bigger problem | [0010](docs/decisions/0010-third-metric-retention-by-channel.md) | Third metric becomes free-credit abuse rate |
| More than about ten metrics, or agents often misuse the tables | [0006](docs/decisions/other.md#0006-semantic-layer-is-dbt-metric-models), [0025](docs/decisions/0025-reuse-existing-mcp-server.md) | MetricFlow, or a typed metric tool for agents |
| Agent users need different access (support versus GTM) | [0025](docs/decisions/0025-reuse-existing-mcp-server.md) | One agent service account per role, with row access policies |
| Amplitude costs above about $60k a year, or below about $25k | [0016](docs/decisions/other.md#0016-honest-estimates) | Above: lead with cost. Below: argue on joins and agents, and cut scope |
| A real-time product need | [0014](docs/decisions/other.md#0014-scheduled-dbt-builds-no-orchestrator-or-streaming) | A stream for that one use case, batch for the rest |

## Known limits

- **One user per team in the synthetic data.** Paid and revenue are team facts, so with bigger teams `dim_users` would count a team's top-up once per member. The fix is a `dim_teams` model at team grain, with the channel from the first member's first touch; user metrics stay at user grain.
- **Channel effects are planted.** The generator sets each channel's signup and AI-use rates, so metric 3 shows the pipeline recovering a known effect, not an insight about Hops.
- **The prototype runs on DuckDB.** The SQL is standard apart from a few date and aggregate functions; the BigQuery port has not been run.

## What is not built

By choice, to keep the prototype small enough to understand fully ([0024](docs/decisions/0024-scope-build-core-describe-rest.md)): clock skew, late events, bots, event renames, CDC deletes, CRM and enterprise deals, BigQuery access controls, monitoring and a live LLM evaluation. Each has its production approach in a decision record or [operations.md](docs/operations.md).
