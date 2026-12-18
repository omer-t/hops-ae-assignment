# Glossary in plain words

Short, everyday explanations of the terms used in this project. Each line is what you could say to someone outside data.

## The tools

| Term | In plain words |
|---|---|
| **Amplitude** | A product analytics tool: it stores what users do in the app and draws charts of it. This is what we propose to switch off. |
| **RudderStack** | The pipe that collects what users do in the app (clicks, actions) and sends it to other tools. It stays. |
| **BigQuery** | Google's data warehouse, which Hops already uses. |
| **Data warehouse** | One large database built for analysis, where data from every system (app, billing, sales) sits side by side so it can be combined. |
| **dbt** | A tool that turns raw data into clean, agreed tables using SQL files, and checks them with tests every time it runs. |
| **Incremental model** | A dbt table that, on each run, processes only new rows (here: the last three days of events) instead of rebuilding everything. Used for events because they are the biggest data. |
| **MetricFlow** | dbt's metrics engine. Each metric is written once in a YAML file; MetricFlow then writes the SQL for any breakdown asked for (by week, month, channel). The `mf` command runs it. |
| **Semantic model** | MetricFlow's description of one table: its keys (entities), the columns you can group by (dimensions) and what can be added up (measures). |
| **Exposure** | A dbt entry naming something outside dbt that reads its tables, here the AI agent, so the lineage graph shows what it depends on. |
| **DuckDB** | A small database that runs on a laptop. The prototype uses it instead of BigQuery so anyone can run it for free. |
| **BI tool** | A dashboard tool (for example Looker or Metabase) where people view charts. |
| **CDC (change data capture)** | Copying a database by sending every change (new row, edit, delete) as it happens, so the copy stays in step. |
| **CRM** | The system where sales and customer relationships are tracked. |

## How the data is shaped

| Term | In plain words |
|---|---|
| **Event** | One recorded action by a user, such as "sent a message" or "ran an agent". |
| **Tracking plan** | The agreed list of events: their names and what each one carries. |
| **Raw / staging / intermediate / marts / metrics** | The steps from messy to finished: raw is as it arrived; staging is cleaned (duplicates removed, personal data dropped); intermediate holds working steps; marts are tidy tables, one row per user or per event; metrics are the finished numbers. |
| **Grain** | What one row of a table stands for: one event, one user, or one week. |
| **Star schema** | A common table layout: one big table of things that happened (here `fct_events`, one row per event) joined to a smaller table that describes who did them (here `dim_users`, one row per user). |
| **Identity stitching** | Working out that several devices (a phone, a laptop) belong to one person, so they are counted once. |
| **anonymous_id / user_id** | The id a browser or app install gets before someone signs in (kept in a cookie across visits, not per session), and the id of the signed-in person. |
| **First touch** | The first page a person ever visited, which tells us how they found Hops (search, partner, ad). |
| **Channel** | How a new user first found Hops, read from the first page they visited. Paid search: they clicked an ad on a search engine. Organic search: they clicked a normal search result. Partner: another company promotes Hops to its own customers, and they clicked its link. Direct: they typed the address, or the source is unknown. Invite: a teammate invited them; these are counted separately. |
| **Seed** | A small reference list kept in the project as a file, such as "which events count as activity". |

## The metrics

| Term | In plain words |
|---|---|
| **WAU (weekly active users)** | How many people did something meaningful in the app in a week. Logging in alone doesn't count. |
| **Signup** | A new account, of two kinds. A team-creator signup starts a new team; an invited signup joins a team someone else created. Conversion is measured on team-creator signups, so a team's payment is counted once. |
| **Funnel** | How many people get from one step to the next: signed up, then tried AI, then paid. |
| **Cohort** | A group of people who signed up in the same week, followed over time. |
| **Complete cohort** | A cohort that has had its full 30 days to pay, so its numbers won't change any more. |
| **Week-4 retention** | The share of people still active 22 to 28 days after they signed up. |
| **Bookings** | Cash received from credit top-ups, minus refunds. The slides show it as "Bookings (credit purchases)". |
| **Usage revenue** | The value of credits actually used, at the price paid for them. Free credits are worth $0. The slides show it as "Revenue (credits used)". |
| **MRR and churn** | Monthly recurring revenue, and customers who stop. On prepaid credits both need a definition (decision 0020). |
| **Small cell** | A group too small (under 20 people) to compare fairly. |

## Checking and trust

| Term | In plain words |
|---|---|
| **Synthetic data** | Made-up data that looks like the real thing, so the prototype can run without customer data. |
| **Answer key** | The true numbers, written by the data generator before it adds the mess, so we can check our results against them. |
| **Planted problem** | Mess added on purpose (duplicates, lost events, refunds) to prove the models clean it up. |
| **Test** | An automatic check that runs on every build and fails loudly if a number is wrong. |
| **Reconciliation** | Comparing our number with the system that owns it, such as paid customers against billing. |
| **Write, audit, publish** | Build new tables out of sight, check them, and only then swap them in, so nobody ever sees numbers that failed a check. |
| **Parallel run** | Running the new setup next to Amplitude for four weeks and comparing the numbers before switching Amplitude off. |

## AI assistants

| Term | In plain words |
|---|---|
| **Agent** | An AI assistant that can look things up and answer questions on its own. |
| **MCP server** | A standard plug that lets an AI assistant read a database. Ours can only read, and only the certified tables: tested, and with no personal data. |
| **Skill** | A short instruction sheet for the assistant: which table answers which question, and the rules to follow. |
| **Golden question** | A question with a known correct answer, re-checked on every build, so we notice if answers go wrong. |

## Access and privacy

| Term | In plain words |
|---|---|
| **PII** | Personal data that identifies someone, such as an email address or name. |
| **Policy tags, masking** | BigQuery labels on sensitive columns, so people without permission see a hidden value instead. |
| **Row access policy** | A rule that lets someone see only some rows, such as one customer's data. |
| **Service account** | A login for a program rather than a person, such as the AI assistant's access. |
