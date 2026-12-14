# Estimates: volume, cost and effort

Every number below shows its inputs and arithmetic, so an interviewer can change one input and see the effect. Prices are public list prices read on 2026-12-14 (sources at the end); they are list prices, not what Hops pays. Where a number is a guess it says so. Decision record: [0016](decisions/0016-estimate-method-and-honest-savings-claim.md).

## 1. Volume (assumption A5)

| Input | Value | Basis |
|---|---|---|
| Monthly active users (MAU) | 50,000 | Assumed (A5); replace with Amplitude's MTU figure |
| Active days per user per month | 15 | Assumed |
| Events per active day | 40 | Assumed; includes page views and autocapture |
| Bytes per event, raw in the warehouse | 1 KB | Assumed; RudderStack rows carry many `context_*` columns |

- Events per month = 50,000 × 15 × 40 = **30,000,000**.
- Raw size per month = 30M × 1 KB = **30 GB**; after 12 months = **360 GB**. BigQuery bills logical (uncompressed) bytes, so 1 KB is the right unit there. Snowflake compresses, so its stored size is likely smaller; we use the same figure and so over-state it.
- Daily load = 30M / 30 = **1M events a day**, about 1 GB.

Sanity check against the brief: this is the same order as the Amplitude Plus calculator's "10M to 70M events" band, so a Plus or Growth plan is the likely comparison.

## 2. Current cost: Amplitude (what we would stop paying)

Amplitude's pricing page (2026-12-14) lists: Free (2M events a month), Plus (starts at $0 with 2M events free, up to 700K MTU or 70M events), Growth and Enterprise (custom, "contact sales"). Its calculator shows these Plus bills: **$94 at 3M events, $720 at 10M, $5,865 at 70M** a month.

Our 30M events sit between the 10M and 70M points. The curve is not linear (price per million events is $72 at 10M and about $84 at 70M), so a straight-line interpolation is only a rough guide:

- 720 + (30 − 10) / (70 − 10) × (5,865 − 720) = 720 + 0.333 × 5,145 ≈ **$2,435 a month**, about **$29k a year** on Plus list price.
- Growth and Enterprise are not public. Growth adds unlimited data access, SSO and more replays; plausibly higher. We do not guess a number. **Question for Hops: what is the actual contract value and renewal date?**

## 3. Proposed run cost

### 3.1 Warehouse: BigQuery

Prices (US multi-region): on-demand **$6.25 per TiB scanned, first 1 TiB a month free**; active logical storage **about $0.023 per GiB-month** (first 10 GiB free); long-term storage (untouched 90 days) about $0.016.

| Line | Arithmetic | Per month |
|---|---|---|
| Storage, month 12 | 360 GiB × $0.023 | **$8.3** (year-1 average about $4.5) |
| dbt builds | Incremental builds scan about 3 GiB of recent events plus about 2 GiB of identity and dimension tables, say 5 GiB per run, plus a weekly full refresh of 360 GiB / 4 → average about 5 + 90/7 ≈ 18 GiB a day ≈ 0.55 TiB a month | **~$0** (inside the free 1 TiB) |
| BI and agent queries | Assume 200 queries a day on modelled tables, 0.3 GiB each = 60 GiB a day = about 1.8 TiB a month; (1.8 + 0.55 − 1) × $6.25 | **~$8** |
| Safety margin | Assume we are wrong by 5× on scanning: (11.8 − 1) × $6.25 | **~$68 worst case** |

Total: **about $20 a month expected, under $100 in a bad case**. Even a 10× error stays small next to Amplitude. Guardrail: a per-project query-bytes cap, so a bad agent query cannot produce a surprise bill (see operations doc).

### 3.2 Warehouse: Snowflake (alternative)

Prices (AWS US): **$2.00 per credit on Standard, $3.00 Enterprise**; storage **$23 per TB a month**. An X-Small warehouse uses 1 credit an hour (Snowflake documentation).

| Line | Arithmetic | Per month (Standard / Enterprise) |
|---|---|---|
| Storage | 0.36 TB × $23 (upper bound; compression helps) | $8 |
| dbt builds | 30 runs × 20 min = 10 hours = 10 credits | $20 / $30 |
| BI and agent queries | Assume 2 hours a day awake on X-Small = 60 credits | $120 / $180 |
| Total | | **~$150 / ~$220** |

Snowflake costs more here because you pay for warehouse time, not bytes scanned, and BI keeps the warehouse awake. It is still a small number. Hops already runs BigQuery ([0019](decisions/0019-bigquery.md)), so Snowflake is shown only for comparison.

### 3.3 Other lines (not all priced)

| Line | Number | Status |
|---|---|---|
| RudderStack | Already paid today; **unchanged by us**. Public price: Growth $265 a month for 1M events, billed per million above that at the tier rate. Taken literally 30M events is far above that tier, so Hops is almost certainly on a custom Enterprise contract. | Public price read; **real figure unknown** |
| CDC for the app database (Datastream, [0021](decisions/0021-cdc-for-app-data.md)); ELT for an external CRM if any | Not looked up. Datastream is priced per GB processed; Fivetran per monthly active row. | **Gap**: price once row counts are known |
| BI tool | Not looked up; depends on the tool and seat count. | **Gap** |
| dbt | dbt Core in GitHub Actions: $0 plus CI minutes. dbt Cloud is optional. | Not material |
| MCP server | One small stateless container. | A few dollars a month; not material |

## 4. People

| Phase | Weeks | Basis |
|---|---|---|
| Raw tables, staging, freshness | 2 | RudderStack warehouse destination plus staging models |
| Identity graph and marts | 2 | The part most likely to overrun |
| Metrics, catalog, agent server, golden questions | 1 to 2 | Prototype already proves the shape |
| Parallel run against Amplitude, then cutover | 2 | Section 9 of the plan, check 4 |
| **Build and migration** | **6 to 8** | One analytics engineer |
| **Steady state** | **about 1 day a week** (20%) | Tracking plan reviews, test failures, new metrics, access requests |

Money, using an assumed loaded cost of **$3,000 per engineer-week** (about $150k a year; change it to Hops' number):

- Build: 6 to 8 weeks × $3,000 = **$18k to $24k once**.
- Upkeep: 0.2 × $150k = **$30k a year**.
- Tooling in section 3: warehouse about $0.3k a year, plus the unpriced ELT and BI lines.

## 5. Does it save money? An honest answer

Compare per year, using Amplitude Plus list price as the baseline:

| | Amplitude Plus | Proposed |
|---|---|---|
| Platform | about $29k | about $0.3k warehouse + ELT + BI (unknown, call it X) |
| People upkeep | Some analyst time, assume 0.05 FTE ≈ $7.5k | $30k |
| One-off | none | $18k to $24k |
| **Year 1** | **about $36k** | **about $48k to $54k + X** |
| **Steady state** | **about $36k** | **about $30k + X** |

At 30M events a month and Plus list price, **cost is roughly break-even and not the reason to move**. The reason is the brief's own: joins with billing and CRM, no lock-in, and agents on governed data. Cost wins if Hops is on Growth or Enterprise (plausible at this volume; typically several times Plus) or if volume grows, because warehouse cost grows slowly with events and Amplitude cost grows with them. We say this plainly in the hand-in rather than claim a saving we cannot show.

### What would flip the answer

| If... | Then |
|---|---|
| Amplitude contract is above about $60k a year | Strong cost case; year 1 pays back inside the year |
| Amplitude contract is below about $25k a year (break-even: contract + $7.5k analyst time = $30k upkeep + X) | Cost case is negative; argue on flexibility and agents only, or reduce scope (skip BI tool, agents on the semantic catalog) |
| Volume is 10× (300M events a month) | BigQuery scan about 10× → about $200 a month; Amplitude would be well above Plus pricing; case strengthens |
| Loaded engineer cost is half our assumption | Upkeep about $15k a year; saves money against Plus at steady state |
| Upkeep is 2 days a week, not 1 | About $60k a year; the project does not pay on cost alone |

## 6. Sources (read 2026-12-14)

- Amplitude pricing: <https://amplitude.com/pricing.md>
- BigQuery pricing: <https://cloud.google.com/bigquery/pricing>
- Snowflake pricing guide: <https://snowflake.com/pricing/pricing-guide>
- RudderStack pricing: <https://www.rudderstack.com/pricing/index.md>

The pages were read through a cached fetch (retrieval times on the pages' own copies range from 2026-10-27 to 2026-12-14), so check the live pages before quoting a figure in the interview.
