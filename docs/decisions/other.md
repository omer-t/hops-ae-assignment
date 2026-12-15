# Other decisions

The lesser decisions, one short entry each. The "learn first" decisions have their own full records (see the [index](README.md)); these are read on demand. Their numbers are IDs and stay as they were, so gaps in the numbering are fine. Each entry gives the choice, why, what we give up, the challenge to expect, and what we would choose if an assumption is wrong. Assumption ids (A1 to A7) and question numbers refer to the [plan](../plan.md).

## 0003: Keep RudderStack

*Proposed.* **Choice:** turn on RudderStack's warehouse destination (raw `tracks`, `identifies`, `pages`), keep its tracking plans as the event contract in git, do identity in dbt rather than RudderStack Profiles, and drop the Amplitude destination only at cutover.
**Why:** the brief says keep it; the destination is a setting, not a build; its public schema lets our synthetic data match exactly; identity is the riskiest logic, so we own it in testable SQL ([0007](0007-identity-stitching.md)).
**Give up:** real-time data (hourly to daily freshness) and whatever Profiles would give for free.
**Challenge:** "Why not Profiles?" We cannot test it against an answer key or explain every rule; if Hops already pays for it, compare its graph with ours as a validation check.
**If our assumptions are wrong:**
- A real-time need (question 4): RudderStack to a stream plus the warehouse destination.
- Hops already uses Profiles across tools: use it, and test it against our identity rules in the parallel run.
- No warehouse destination on the plan (A3): upgrade the plan or use RudderStack's S3 destination. Still configuration.

## 0005: Prototype on DuckDB and dbt

*Accepted.* **Choice:** DuckDB with dbt Core and dbt-duckdb; a Makefile runs everything (`make demo`).
**Why:** free, local, no credentials, so anyone can run it in seconds; dbt is the production tool we propose, so this is the real design at small scale, and dbt gives tests, lineage and the descriptions the agent reads.
**Give up:** proof that it runs on BigQuery. A few SQL functions differ (mostly dates), so the port is a short list.
**Challenge:** "DuckDB isn't production." Correct, and we do not propose it: Hops runs BigQuery. The dbt project is the deliverable and the engine is swappable.
**If our assumptions are wrong:**
- Interviewers want to see a cloud warehouse: add a BigQuery or Snowflake dbt target; models unchanged.
- Hops shares a real RudderStack sample: same stack, run on the sample.

## 0006: Semantic layer is dbt metric models

*Proposed.* **Choice:** each metric is a dbt model at a fixed grain with its breakdowns, described in the model descriptions; MetricFlow or Cube is the named production upgrade (a `shortcut:` comment says so).
**Why:** it gives the property that matters, one tested definition read by people and agents, with the least machinery, and every number traces to readable SQL. The marts and definitions carry over to MetricFlow.
**Give up:** arbitrary slicing. A slice nobody pre-built falls back to `run_sql`, which the skill labels ungoverned.
**Challenge:** "This isn't a real semantic layer." It is the smallest one, with a named trigger to move: people need slices we did not pre-build, or metric tables start to multiply.
**If our assumptions are wrong:**
- More than about ten metrics, or frequent new breakdowns: dbt Semantic Layer (MetricFlow).
- Metrics served to an application with caching: Cube.
- Hops' BI tool already has a semantic layer people use (for example Looker): define metrics there and expose them to agents through it.

## 0011: Synthetic data with an answer key

*Proposed; refined by [0026](#0026-generator-shape-and-scope).* **Choice:** a seeded Python generator writes RudderStack-shaped tables with planted problems and the true metric values, computed from the clean truth before noise. dbt tests compare model output to that key.
**Why:** it turns "how do you know it is right?" into a passing test, and the RudderStack schema means our staging models are the ones we would use in production. Each planted case maps to one rule and one test.
**Give up:** surprises we did not think of. The key proves only the cases we planted; real validation is the Amplitude parallel run (plan section 9).
**Challenge:** "You wrote both the data and the models, of course they agree." The key comes from the clean world and the models see only the noisy tables; but it cannot catch a misread business rule, which is why the written definitions and the parallel run exist.
**If our assumptions are wrong:**
- A real Hops sample is available: validate on it, keep the generator for edge cases.
- Interviewers care more about speed: same method, fewer planted cases.

## 0014: Scheduled dbt builds, no orchestrator or streaming

*Proposed.* **Choice:** `dbt build` hourly or daily on a schedule (GitHub Actions or dbt Cloud). Add an orchestrator when several dependent pipelines exist; add streaming only for a real-time requirement.
**Why:** one scheduled job needs no orchestrator, and hourly freshness is enough for weekly metrics, funnels and retention.
**Give up:** real-time dashboards and alerts on product events.
**Challenge:** "A PM wants launch numbers live." Hourly builds give same-day numbers; for live launch monitoring, RudderStack can also feed a lightweight real-time tool for that one need.
**If our assumptions are wrong:**
- A real-time need (question 4): a stream for that use case, batch for the rest.
- Several dependent pipelines (ML features, reverse ETL): Dagster or Airflow.
- Hops already pays for dbt Cloud: use its jobs.

## 0016: Honest estimates

*Proposed.* **Choice:** estimate bottom-up from stated inputs (users, events, bytes), public list prices and people cost, with a table of what flips the answer ([estimates.md](../estimates.md)). Count only the extra people time the move causes (Hops already runs BigQuery and dbt and is hiring this role), which gives: break-even in year 1, then about $20k a year saved against Amplitude Plus list price, more on a bigger contract. Cost is one of three reasons, beside joins and agents.
**Why:** an interviewer will change an input and a model with visible inputs survives that. People cost dwarfs warehouse cost (about $0.3k a year), so it must be in; but only the extra time counts, because the role exists anyway. A saving shown from the cheapest public price is a floor that holds up when an interviewer pushes on it.
**Give up:** a precise saving, because Hops' real contract is unknown; and list prices come from cached pages, so Hops' real prices differ.
**Challenge:** "Where is the saving?" About $20k a year from year 2 at Plus list price, the cheapest plan that fits; more on Growth or Enterprise. It turns negative only below about $8k a year plus the BI tool ([estimates section 5](../estimates.md#5-does-it-save-money)). "Isn't your time a cost?" Yes, the extra 0.1 FTE is counted; the rest of the role exists anyway. Question 6 asks for the contract.
**If our assumptions are wrong:**
- Amplitude on Growth or Enterprise (above about $60k a year): the build pays back within months.
- No existing data work to share the role with, so the move takes the full 0.2 FTE: about break-even; lead with joins and agents.
- Under 10M events a month (A5): argue flexibility only; consider PostHog Cloud or Amplitude Free.
- Loaded engineer cost differs: rerun the table; the method does not change.

## 0017: Data quality gates and few alerts

Moved to its own record: [0017](0017-data-quality-gates-and-few-alerts.md).

## 0018: Event changes through git

Moved to its own record: [0018](0018-event-changes-through-git.md).

## 0021: CDC for app data

*Proposed.* **Choice:** replicate the app database (users, teams, credit ledger) to BigQuery with Datastream or whatever Hops already uses. Staging builds current state from change rows; a dbt snapshot keeps history for slow-changing fields; hard deletes are honoured, so a deleted user leaves the marts and their events are detached from PII through the identity graph.
**Why:** reuse the GCP-native tool; deletes are where metrics silently drift, so we decide the rule (published weekly aggregates are kept, the person's rows go) instead of discovering it.
**Give up:** some staging complexity for current state and deletes. Not built in the prototype ([0024](0024-scope-build-core-describe-rest.md)).
**Challenge:** "A user is deleted; does last month's WAU change?" Published aggregates stay as they were; a full rebuild would drop that user, which we say in the metric's caveats.
**If our assumptions are wrong:**
- Hops already replicates with Fivetran or custom code: use it with the same modelling rules.
- Small database, no history needed: daily snapshots plus a deleted-ids feed.
- Published numbers must be exactly reproducible: freeze metric tables per period.

## 0022: BigQuery native access controls

Moved to its own record: [0022](0022-bigquery-native-access-controls.md).

## 0026: Generator shape and scope

*Accepted; refines [0011](#0011-synthetic-data-with-an-answer-key).* **Choice:** one short module (`generator/generate.py`, about 400 lines) simulates a clean world, derives the answer key from it, then wraps the rows in RudderStack envelopes and plants six problems: duplicate delivery, anonymous browsing then identify, one user on two devices, internal and test users, a dropped `credits_purchased` event (about 10 percent), and a refunded first top-up. Billing is a credit ledger ([0020](0020-metrics-for-credit-pricing.md)); one user per team; USD only. The key is `expected/user_truth.csv`, one row per user, so a failing test can be diffed by user, and a pytest recomputes WAU and the paid count from the noisy tables with independent SQL. Shared definitions live in `generator/reference/*.csv`, read by dbt as seeds, so the key and the models cannot drift on what "meaningful" or "paid search" mean.
**Why:** each planted problem is a sentence in the interview and a test in the repo; thirteen would dilute that. The ledger gives a realistic funnel without a billing simulator.
**Give up:** clock skew, late events, bots, renames, shared devices, email casing, CDC changes, non-USD and enterprise deals are described, not shown. Volumes are small (791 signups), so many week-and-channel cells are under 20 and flagged.
**Challenge:** "You left out the cases that hurt most." On purpose, to stay explainable; clock skew and late events are one staging rule each, listed in the plan, and adding either is under 20 lines plus a test.
**If our assumptions are wrong:**
- Interviewers want robustness over speed: add clock skew, late events and a rename (about 60 lines, three tests).
- Most revenue is sales-led: add `crm.deals` and a CRM lead-source fallback for channel.
- Real Hops data is available: sample it, compare with a trusted report, keep the key for edge cases.
- Teams usually have many members: add invited teammates, so team-level and user-level paid differ.

## 0028: Recorded demo, live only if asked

*Accepted.* **Choice:** play a 60 to 90 second recording of `make demo` and of Claude Code answering one question through the read-only connector, with its own file and command tools turned off, and talk over it. Run it live only if the interviewers ask; the saved text output in `docs/presentation/demo-output.txt` is the last fallback. Setup, recording steps and script: [demo-setup.md](../presentation/demo-setup.md).
**Why:** the brief asks for a prototype that answers the questions end to end and grades whether the candidate can explain and defend it, not live typing. A recording keeps all the evidence and removes the live risks (environment, network, AI wording that varies), so the time goes to explaining why each check exists.
**Give up:** the "nothing up my sleeve" effect of a live run. We offer a live run on request, so they can still have it.
**Challenge:** "How do we know the recording is real?" Offer to run `make demo` live; it is one command and gives the same result every time. They can also clone the repository and run it themselves in about 10 seconds.
**If our assumptions are wrong:**
- Interviewers expect a live run, or the format is hands-on: run `make demo` live from the setup guide; ask the agent only if time allows.
- The candidate is comfortable in a terminal: run it all live; the recording becomes the fallback.
- Interview is short: skip the demo and show the saved output on the backup slide.
