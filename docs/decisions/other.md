# Other decisions

The lesser decisions, one short entry each. The main decisions have their own full records (see the [index](README.md)); these are read on demand. Their numbers are IDs and stay as they were, so gaps in the numbering are fine. Each entry gives the choice, why, what we give up, the challenge to expect, and what we would choose if an assumption is wrong. Assumption ids (A1 to A7) and question numbers refer to the [plan](../plan.md).

## 0003: Keep RudderStack

*Proposed.* **Choice:** turn on RudderStack's warehouse destination (raw `tracks`, `identifies`, `pages`), keep its tracking plans as the event contract in git, do identity in dbt rather than RudderStack Profiles, and drop the Amplitude destination only at cutover.
**Why:** RudderStack already collects the events and is not what the brief asks to retire; the destination is a setting, not a build; its public schema lets our synthetic data match exactly; identity is the riskiest logic, so we own it in testable SQL ([0007](0007-identity-stitching.md)).
**Give up:** real-time data (hourly to daily freshness) and whatever Profiles would give for free.
**Challenge:** "Why not drop RudderStack too?" It is the part that works: the app already sends to it, and replacing it means re-instrumenting every client for no gain in the three goals. If its price ever becomes the problem, replacing it is a separate project. "Why not Profiles?" We cannot test it against an answer key or explain every rule; if Hops already pays for it, compare its graph with ours as a validation check.
**If our assumptions are wrong:**
- A real-time need (question 4): RudderStack to a stream plus the warehouse destination.
- Hops already uses Profiles across tools: use it, and test it against our identity rules in the parallel run.
- No warehouse destination on the plan (A3): upgrade the plan or use RudderStack's S3 destination. Still configuration.

## 0005: Prototype on DuckDB and dbt

*Accepted.* **Choice:** DuckDB with dbt Core and dbt-duckdb; a Makefile runs everything (`make demo`).
**Why:** free, local, no credentials, so anyone can run it in seconds; dbt is the production tool we propose, so this is the real design at small scale, and dbt gives tests, lineage and the descriptions the agent reads.
**Give up:** proof that it runs on BigQuery. The SQL uses DuckDB functions in almost every model, so the port is real but small work (below).
**On BigQuery** (the function port is described, not built; the incremental event models are built, [0030](0030-incremental-event-models.md)):
- About ten function renames, roughly half a day: `count(*) filter (where x)` becomes `countif(x)`, `x::date` becomes `cast(x as date)`, `date_trunc('week', ts)` becomes `date_trunc(date(ts), isoweek)` (plain `week` starts on Sunday), `arg_min` becomes `min_by`, `split_part` becomes `split(...)[safe_offset(n)]`, and `generate_series`, `epoch()` and `exclude` become `generate_date_array`, `unix_seconds` and `except`. The answer-key tests prove the port gives the same numbers.
- The RudderStack staging models and `fct_events` are incremental in the prototype already: each run reads rows received in the last three days and replaces rows by id. On BigQuery they are also partitioned by event date and clustered by user id (set in each model's config), so BigQuery skips data it does not need ([0030](0030-incremental-event-models.md)).
- Why: BigQuery bills by data scanned. A full daily rebuild is still cheap after a year (about $60 a month), but it grows every month and gets slow. The cost estimate already assumes incremental builds ([estimates](../estimates.md#31-warehouse-bigquery)).
- RudderStack's BigQuery loader keeps duplicates, and offers its own de-duplicated views over the last 60 days; our staging does the same de-duplication on the full history.
**Challenge:** "DuckDB isn't production." Correct, and we do not propose it: Hops runs BigQuery. The dbt project is the deliverable; moving it is about ten function renames, not a redesign; the event models are already incremental.
**If our assumptions are wrong:**
- A cloud warehouse must be shown: add a BigQuery dbt target (BigQuery's free sandbox is enough) and port the functions listed above.
- Hops shares a real RudderStack sample: same stack, run on the sample.

## 0006: Semantic layer is dbt metric models

Moved to its own record: [0006: Define the metrics once in MetricFlow](0006-metrics-layer-roadmap.md).

## 0011: Synthetic data with an answer key

*Accepted (built); refined by [0026](#0026-generator-shape-and-scope).* **Choice:** a seeded Python generator writes RudderStack-shaped tables with planted problems and the true metric values, computed from the clean truth before noise. dbt tests compare model output to that key.
**Why:** it turns "how do you know it is right?" into a passing test, and the RudderStack schema means our staging models are the ones we would use in production. Each planted case maps to one rule and one test.
**Give up:** surprises we did not think of. The key proves only the cases we planted; real validation is the Amplitude parallel run (plan section 9).
**Challenge:** "You wrote both the data and the models, of course they agree." The key comes from the clean world and the models see only the noisy tables; but it cannot catch a misread business rule, which is why the written definitions and the parallel run exist.
**If our assumptions are wrong:**
- A real Hops sample is available: validate on it, keep the generator for edge cases.
- Speed matters more than coverage: same method, fewer planted cases.

## 0014: Scheduled dbt builds, no orchestrator or streaming

*Proposed.* **Choice:** `dbt build` hourly or daily on a schedule (GitHub Actions or dbt Cloud). Add an orchestrator when several dependent pipelines exist; add streaming only for a real-time requirement.
**Why:** one scheduled job needs no orchestrator, and hourly freshness is enough for weekly metrics, funnels and retention. The prototype already runs the same build in GitHub Actions on every pull request ([ci.yml](../../.github/workflows/ci.yml)); production adds a schedule and the BigQuery target.
**Give up:** real-time dashboards and alerts on product events.
**Challenge:** "A PM wants launch numbers live." Hourly builds give same-day numbers; for live launch monitoring, RudderStack can also feed a lightweight real-time tool for that one need.
**If our assumptions are wrong:**
- A real-time need (question 4): a stream for that use case, batch for the rest.
- Several dependent pipelines (ML features, reverse ETL): Dagster or Airflow.
- Hops already pays for dbt Cloud: use its jobs.

## 0016: Honest estimates

*Proposed.* **Choice:** estimate bottom-up from stated inputs (users, events, bytes), public list prices and people cost, with a table of what flips the answer ([estimates.md](../estimates.md)). Count only the extra people time the move causes (Hops already runs BigQuery and dbt and is hiring this role), which gives, at the assumed 30M events a month: break-even in year 1, then about $21k a year saved against Amplitude Plus list price, more on a bigger contract. The saving follows event volume, because Amplitude's price does: break-even is near 10M events a month ([estimates section 5](../estimates.md#5-does-it-save-money)). Cost is one of three reasons, beside joins and agents.
**Why:** a reader will change an input and a model with visible inputs survives that. People cost dwarfs warehouse cost (about $0.3k a year), so it must be in; but only the extra time counts, because the role exists anyway. A saving shown from the cheapest public price is a floor that holds up when someone pushes on it.
**Give up:** a precise saving, because Hops' real contract is unknown; and list prices come from cached pages, so Hops' real prices differ.
**Challenge:** "Where is the saving?" At 30M events a month, about $21k a year from year 2 at Plus list price; near zero at 10M; negative at 3M (the volume table in estimates section 5), the cheapest plan that fits; more on Growth or Enterprise. It turns negative only below about $8k a year plus the BI tool ([estimates section 5](../estimates.md#5-does-it-save-money)). "Isn't your time a cost?" Yes, the extra 0.1 FTE is counted; the rest of the role exists anyway. Question 6 asks for the contract.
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

*Proposed.* **Choice:** replicate the app database (users, teams, credit ledger) to BigQuery with Datastream or whatever Hops already uses. Datastream runs in append-only mode, which keeps every change as a row, because churn and deletions need history. Staging builds current state from change rows; a dbt snapshot keeps history for slow-changing fields; hard deletes are honoured, so a deleted user leaves the marts and their events are detached from PII through the identity graph.
**Why:** reuse the GCP-native tool; deletes are where metrics silently drift, so we decide the rule (published weekly aggregates are kept, the person's rows go) instead of discovering it.
**Give up:** some staging complexity for current state and deletes. Not built in the prototype ([0024](0024-scope-build-core-describe-rest.md)).
**Challenge:** "A user is deleted; does last month's WAU change?" Published aggregates stay as they were; a full rebuild would drop that user, which we say in the metric's caveats.
**If our assumptions are wrong:**
- Hops already replicates with Fivetran or custom code: use it with the same modelling rules.
- Small database, no history needed: daily snapshots plus a deleted-ids feed.
- Published numbers must be exactly reproducible: freeze metric tables per period.
- Card payments are recorded in a payment provider (for example Stripe), not the app database: load it with a managed connector (a service that copies another system's data into the warehouse on a schedule); the two `stg_billing__` models read from it and nothing downstream changes; compare it with the credit ledger.

## 0022: BigQuery native access controls

Moved to its own record: [0022](0022-bigquery-native-access-controls.md).

## 0026: Generator shape and scope

*Accepted; refines [0011](#0011-synthetic-data-with-an-answer-key).* **Choice:** one short module (`generator/generate.py`, about 600 lines) simulates a clean world, derives the answer key from it, then wraps the rows in RudderStack envelopes and plants six problems: duplicate delivery, anonymous browsing then identify, one user on two devices, internal and test users, a dropped `credits_purchased` event (about 10 percent), and a refunded first top-up. Billing is a credit ledger ([0020](0020-metrics-for-credit-pricing.md)); about a fifth of teams have 2 to 5 people (150 teams, 228 invited members; an assumed share, no Hops figure), so the team-level rules for paid and revenue are tested against the key; USD only. The key is `expected/user_truth.csv`, one row per user, so a failing test can be diffed by user, and a pytest recomputes WAU and the paid count from the noisy tables with independent SQL. Shared definitions live in `generator/reference/*.csv`, read by dbt as seeds, so the key and the models cannot drift on what "meaningful" or "paid search" mean.
**Why:** each planted problem is one sentence to explain and one test in the repo; thirteen would dilute that. The ledger gives a realistic funnel without a billing simulator.
**Give up:** clock skew, late events, bots, renames, shared devices, email casing, CDC changes, non-USD and enterprise deals are described, not shown. Volumes are small (1,019 signups: 791 team-creator, 228 invited), so many week-and-channel cells are under 20 and flagged.
**Challenge:** "You left out the cases that hurt most." On purpose, to stay explainable; clock skew and late events are one staging rule each, listed in the plan, and adding either is under 20 lines plus a test.
**If our assumptions are wrong:**
- Robustness matters more than speed: add clock skew, late events and a rename (about 60 lines, three tests).
- Most revenue is sales-led: add `crm.deals` and a CRM lead-source fallback for channel.
- Real Hops data is available: sample it, compare with a trusted report, keep the key for edge cases.
- Most Hops teams have many members, or revenue is sales-led: build a team-level model (`dim_teams`, a team funnel) instead of adding more members to user-level tables ([0027](0027-dbt-models-tested-against-answer-key.md)).

## 0028: Proof it runs: saved output and saved agent answers, nothing live

*Accepted.* **Choice:** nothing runs during the interview. The saved output of `make demo` ([demo-output.txt](../presentation/demo-output.txt)) is shown on one slide. The agent's saved answers to four plain questions ([agent-answers.txt](../presentation/agent-answers.txt)) are shown on the next two: all four, shortened, under what the agent reads, then the one answer that was wrong at first and how it was fixed. Setup for anyone who wants to run it: [demo-setup.md](../presentation/demo-setup.md).
**Why:** for dbt, every line of text is a check that passed, so a live run adds nothing. For the agent, wording varies between runs, so one live answer proves less than it seems. The time goes to the decisions the brief asks me to defend.
**Give up:** the effect of a live run. Instead, GitHub Actions runs `make test` on every change, in public, and anyone can clone the repository and run `make demo` in under a minute.
**Challenge:** "How do we know the output is real?" The public GitHub Actions runs show the same command passing on every change, and it gives the same result every time; clone and run it. "Why no live agent?" One live answer is one sample of wording that varies; the saved answers, including the one that was wrong, show more.
**If our assumptions are wrong:**
- The interviewers ask to see it run: one command from the setup guide, then one agent question.
- The interview is short: the saved output gets one sentence; the agent story keeps its two minutes.

## 0029: Keep Amplitude's history

*Proposed (described, not built).* **Choice:** before the Amplitude contract ends, download all raw events once with Amplitude's Export API (the service that hands back raw event files), load them into their own BigQuery dataset (`raw_amplitude`), map old event names to the event catalog, and compare the overlap weeks with the RudderStack data during the parallel run.
**Why:** the first question from a product manager is whether last year's retention chart survives. Years of history are worth more than the export costs, and they cannot be fetched once the contract ends.
**Give up:** a perfect join of old and new: Amplitude's own user merges and event names differ from ours, so old weeks are kept as their own source and labelled, not silently mixed in.
**Challenge:** "Do we lose history?" No: it is exported once and kept in BigQuery. Metrics before the cutover read from it, after it from RudderStack, and the parallel-run weeks show how far the two differ.
**If our assumptions are wrong:**
- Nobody uses history older than a year: export the last year only.
- RudderStack has been loading a warehouse for years already: use that history and skip the export.
- The contract forbids bulk export or the volume is very large: export only the events the metrics need.

## 0031: Browse the models with DuckDB's built-in viewer

*Accepted.* **Choice:** `make view` opens DuckDB's own local web viewer (the "DuckDB UI", part of DuckDB since 1.2) on `data/warehouse.duckdb`, attached read-only as `warehouse` (the viewer keeps its own small state in memory, so it needs a writable main database). It lists every schema and table (staging, intermediate, marts, metrics, answer_key), shows rows and column summaries, and runs SQL. In VS Code, dbt Power User's "Execute Query" link above each model does the same for one model.
**Why:** nothing to build or install: the viewer comes with the DuckDB package we already use, and read-only means it can't change the data. It is the prototype's stand-in for the BigQuery console.
**Give up:** it needs internet on first use (DuckDB downloads the viewer once), and while it is open it holds the file, so stop it before the next `make demo`.
**Challenge:** "Why not a BI tool?" The viewer is for checking the models while building; people would read the metrics in the BI tool in production (decision 0002).
**If our assumptions are wrong:**
- No internet at the interview: use "Execute Query" in VS Code or `dbt show --select <model>`.
- Reviewers want a dashboard: Looker Studio on BigQuery in production; not built in the prototype (decision 0024).
