# Operations: running it after launch

Covers the brief's "ongoing ownership": data quality and monitoring, schema and event changes, sensitive-data access, and failure risks with detection. Owner: one analytics engineer (about one day a week, see [estimates](estimates.md)). Decisions: [0022](decisions/other.md#0022-bigquery-native-access-controls), [0021](decisions/other.md#0021-cdc-for-app-data), [0014](decisions/other.md#0014-scheduled-dbt-builds-no-orchestrator-or-streaming), [0017](decisions/other.md#0017-data-quality-gates-and-few-alerts), [0018](decisions/other.md#0018-event-changes-through-git).

## 1. Data quality and monitoring

Four layers, from cheapest to most expensive to fix. A problem should be caught at the earliest layer that can see it.

| Layer | What | Runs | Severity |
|---|---|---|---|
| 1. Source freshness | Every raw source (`rudderstack.tracks`, `app.users`, `billing.*`, `crm.*`) has `loaded_at_field`. | Every build | warn after 6 h, error after 24 h (tune per source) |
| 2. Schema tests | `unique`, `not_null`, `relationships`, `accepted_values` on staging and marts; model contracts on marts (section 2). | Every build | error blocks the build |
| 3. Business-rule tests | Funnel counts never increase down the funnel; WAU never exceeds users created to date; channel shares sum to 100%; no email-shaped strings in marts. | Every build | error |
| 4. Reconciliations and anomaly checks | Signup events vs `app.users` (tracking health); paid users vs billing (exact); CRM accounts vs workspaces; daily volume per event vs trailing 4-week same-weekday median. | Every build | warn at ±25%, error at ±40% (volume); reconciliations by metric |

Rules that keep this usable:

- **Errors stop publishing.** `dbt build` runs in dependency order and a failed test skips the models downstream of it. dbt has already written the model that failed, so the build writes to a staging dataset and swaps it into the published datasets only when every test passes (write, audit, publish). People and agents keep reading yesterday's last good data rather than a half-built day. In the prototype, `make` stops before writing the agent's database, which is the same idea on one file. The catalog states the data's "as of" time so an agent can say "data as of 06:00 UTC".
- **Warnings go to a channel, errors page the owner in working hours.** One Slack channel, one named owner. No dashboard of dashboards.
- **Alerts must be actionable.** Each alert text says which check, which source, the value and the usual cause. A check that fires more than twice without action is tuned or deleted.
- **Prototype scope:** layer 2 runs in `make demo`, and the answer-key diffs stand in for layer 4's reconciliations. Freshness (layer 1), the business-rule tests (layer 3), the volume check, write-audit-publish and Slack delivery are documented, not built (name what we skip).

Metric-level checks for the three prototype metrics are in the [README](../README.md#the-three-metrics); the parallel run against Amplitude (plan section 9, check 4) is the first big test of all of them.

## 2. Schema and event changes

Two kinds: events from the product (instrumentation) and tables from other systems (billing, CRM, app DB).

**Instrumentation events**

1. The tracking plan lives in git. A new or changed event is a pull request: name, properties, types, owner, and whether it is a "meaningful" event for WAU.
2. RudderStack enforces the plan at ingestion (violating events are dropped or flagged per its tracking-plan settings, set to flag-and-forward at first so nothing is lost silently).
3. **Renames** go through the `event_aliases` seed (old name, new name, effective date) so history stays continuous. Described, not built: the prototype has no rename ([0026](decisions/other.md#0026-generator-shape-and-scope)).
4. **Unknown events** land in raw but do not reach metrics until added to the `event_catalog` seed. A daily "new event names" report lists them, which also catches an engineer shipping an event without a pull request.
5. **Breaking changes** (removing a property, changing a type): the tracking-plan pull request must list the models using it. CI runs `dbt build` with the plan's new schema on a copy.

**Downstream models**

- Marts have dbt **model contracts** (column names, types, constraints). A breaking change fails CI instead of breaking a dashboard or an agent quietly.
- Metric definitions change by pull request, reviewed by the metric owner. The catalog (`metrics.yml`) carries a version and a changelog line, and the agent returns the version it used.
- **Source tables from billing or CRM:** staging models select columns explicitly, never `select *`, so an added column is harmless and a dropped one fails loudly in staging.
- Backfills: when a definition changes, the metric tables are rebuilt in full (they are small), and the changelog says from when the numbers changed.

## 3. Sensitive-data access

Principle: PII stays in staging and one restricted model; everything else, including every agent, sees none. Enforced with BigQuery policy tags, masking and row access policies; customer content is never ingested ([0022](decisions/other.md#0022-bigquery-native-access-controls)).

| Role | Can read | Cannot read |
|---|---|---|
| Analytics engineer (owner) | Raw, staging, marts, `dim_users_pii` | n/a; every access logged by the warehouse |
| Analyst, PM | Marts and metrics | Raw, staging, `dim_users_pii` |
| Support (if needed) | Marts, plus `dim_users_pii` through a logged, time-limited grant | Raw |
| Agent service account | Marts and metrics through the MCP server only | Raw, staging, `dim_users_pii` |
| RudderStack and ELT loaders | Write to raw only | Everything else |

Controls:

- **No PII in marts.** Emails are lower-cased and trimmed in staging, used for joins, then replaced by a salted hash. Free text properties are dropped in staging unless allowlisted.
- **PII scan test:** fails the build if a regular expression for email addresses (and for phone-like numbers) matches any string column in marts or metrics. Catches the common leak, an engineer adding `email` to an event property.
- **The agent's SQL access** is read-only and can only reach the `metrics` and non-PII `marts` (a separate database file in the prototype, an IAM-limited service account in BigQuery), with a per-query bytes-billed cap in production. See [0025](decisions/0025-reuse-existing-mcp-server.md).
- **Audit log:** every MCP tool call is logged with the asking user, tool, arguments and rows returned. The owner reviews unusual use monthly (volume, queries outside metric tables, repeated failures). Warehouse access logs cover direct access.
- **Deletion requests (GDPR or similar):** (1) look up the `user_id` and all `anonymous_id`s in the identity graph; (2) delete those rows from raw RudderStack tables, `app`, `billing` (where retention rules allow), and `crm`; (3) add them to the RudderStack suppression list so new events are dropped; (4) rebuild models; (5) record who, when and what in a request log. Fixture test: after the procedure, a search of every table by the user's ids and hashed email returns nothing. Backups and time-travel retention delay full removal; the policy states how long.
- **Secrets:** loader and service-account credentials live in the CI secret store and the warehouse's role system, rotated at least yearly. None in the repo.

## 4. Main failure risks and how we detect them

Likelihood and impact are our judgement for a team of one. "Detect" is what fires; "Recover" is the first move.

| # | Risk | Likelihood | Impact | Detect | Recover |
|---|---|---|---|---|---|
| 1 | SDK release stops sending an event, or sends it with a new name | High | A metric silently drops | Daily volume check per event vs same-weekday median; new-event-names report | Fix the SDK or add an alias; backfill if the events were buffered |
| 2 | RudderStack warehouse sync stalls or fails | Medium | Stale numbers | Source freshness warn/error | Check RudderStack sync status; re-sync; note staleness in the catalog |
| 3 | Duplicate delivery or late events inflate or shift counts | High | Small counting errors | Duplicate-id test on raw (`unique` after dedupe); late-arrival lookback window; event lag metric | Widen the lookback; rebuild affected days |
| 4 | Identity bug merges or splits people | Medium | WAU, funnel and attribution wrong, slowly | Users-per-person ratio check; fixtures with known tricky identities (shared device, many devices); stitched users vs `app.users` | Fix rules, rebuild identity graph |
| 5 | Ad blockers drop client events | High, constant | Event-based counts low | Signup events vs `app.users` reconciliation reports the gap | The app DB and credit ledger are the source of truth for signup and paid ([0020](decisions/0020-metrics-for-credit-pricing.md)); consider server-side tracking for key events |
| 6 | Billing or CRM schema or semantics change | Medium | Paid counts wrong | Billing reconciliation (exact); explicit-column staging fails on drops | Update staging; re-run reconciliation |
| 7 | Metric definition drift: BI and agent give different answers | Medium | Loss of trust | Both read the same metric tables; golden-question tests; no metric logic in BI | Move the logic into dbt; delete the BI copy |
| 8 | Agent answers from wrong ad hoc SQL | Medium | Bad decisions | Skill tells the agent to prefer metric tables; share of queries outside metric tables in the audit log; golden questions on the governed path | Add the question as a governed metric if it recurs |
| 9 | PII leaks into events or a mart | Low to medium | Compliance incident | PII scan test; role grants reviewed quarterly | Purge, rotate, notify per policy; fix tracking plan |
| 10 | Runaway query cost (agent or BI) | Medium | Surprise bill | Per-project bytes cap (BigQuery) or resource monitor (Snowflake); daily spend alert at 3× average | Cap, kill query, tighten tool limits |
| 11 | dbt build fails and nobody notices | Medium | Everyone reads yesterday's data | CI failure notification; "data as of" time in every answer; freshness on marts | Fix and re-run; the as-of time stops silent staleness |
| 12 | Key person leaves, knowledge lost | Medium | Nobody can run it | Decision log, this document, runbooks in git; a second person completes a deploy once a quarter | Handover from the repo alone |
| 13 | Tests become noise and are ignored | Medium | Real failures missed | Alert review in the monthly check; delete or tune checks that fire without action | Prune checks |

## 5. Monthly routine (about half a day)

1. Review warnings of the last month; tune or remove checks that were noise.
2. Review new-event-names report and the tracking-plan pull requests merged.
3. Review agent audit log: top users, top queries outside metric tables, failures; promote recurring queries into metrics.
4. Check spend against the estimate ([estimates](estimates.md)); revisit if above 3× expected.
5. Re-run the golden questions and the Amplitude comparison (while Amplitude still runs).
