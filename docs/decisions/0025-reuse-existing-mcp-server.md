# 0025: Reuse an existing MCP server; govern with a restricted database and a skill

- **Status:** Accepted
- **Date:** 2026-12-14
- **See:** [agent/SKILL.md](../../agent/SKILL.md), [README](../../README.md#run-it)

## Context

The role says the job includes maintaining "AI-agent skills for self-service analytics" and investigating wrong agent answers. We first planned a custom MCP server with three tools. Existing servers already do this: MotherDuck's open-source DuckDB MCP server opens a local DuckDB file read-only, and Google offers MCP tools for BigQuery (MCP Toolbox for Databases and BigQuery's own MCP tools). Writing our own adds code to build, test and defend.

## Options considered

| Option | For | Against |
|---|---|---|
| Custom MCP server with typed tools | Exactly the tools we want | Code to write, test and explain |
| **Existing DuckDB MCP server (`mcp-server-motherduck`, read-only) on an agent-only database file + a SKILL.md** | No server code; read-only by default; same pattern as Google's BigQuery MCP tools in production | Generic SQL tool, so governance comes from what the database contains, the server's settings and the skill |

And for what the agent's database holds:

| Option | For | Against |
|---|---|---|
| Only the three metric tables | Smallest surface; the agent can't recompute a metric wrongly | Can't answer any follow-up ("which features do paying users use?"), which is half of what Amplitude is used for |
| **Metric tables plus two non-PII marts (`dim_users`, `fct_events`)** | Follow-ups work; the planted wrong answer can actually happen, so the skill and golden question are tested for real | The agent can write wrong SQL on the marts; the skill and golden questions have to catch it |
| The whole warehouse | Nothing to maintain | Raw PII, staging, the answer key: no governance at all |

## Decision

- After `dbt build` passes, `make agent` writes `data/agent.duckdb` from [`agent/export.sql`](../../agent/export.sql): the three metric tables, plus `dim_users` and `fct_events` without internal users and without the device id. This is the prototype's version of an agent service account that IAM limits to the `metrics` and `marts` datasets.
- [`.mcp.json`](../../.mcp.json) runs `mcp-server-motherduck` 1.1.1 (pinned) on that file. It is read-only by default, and `--init-sql` turns off file access (`enable_external_access = false`) and locks the configuration. Tested on 2026-12-14: writes, `read_csv` on the answer key and `ATTACH` of the raw database are all refused, and the agent can't switch the setting back. Without the init SQL, the agent could read any CSV on disk.
- [`agent/SKILL.md`](../../agent/SKILL.md) tells the agent which table answers which question, the definitions to quote, seven rules (metrics first, paid never from events, check cohort completeness, sum then divide, small cells, count teams once, say what you don't know), defaults for what a question leaves out, and the wrong-answer loop.
- [`agent/golden_questions.yml`](../../agent/golden_questions.yml) has six questions, each with the answer an agent should give, the SQL, the expected result copied from the answer key, and the pitfall it guards. [`agent/golden.py`](../../agent/golden.py) runs them read-only against `agent.duckdb`, after checking that the file holds only the five allowed tables and no PII column (a check on column names, not contents). `make demo` and `make test` run it. Each question prints the dbt model files it reads, and the agent is a dbt exposure ([exposures.yml](../../dbt/models/exposures.yml)), so dbt's lineage graph shows every model the agent depends on. No AI runs in these tests: they pin the numbers and the rules as SQL, and deleting a rule from the skill would not fail them. The agent itself was tested by asking it four plain questions through Claude Code, with its own file and command tools off ([answers](../presentation/agent-answers.txt)). Three were right the first time. "How many teams have paid us?" opened with 64, the teams that paid within 30 days of signup, and kept the right number, 69, in a caveat further down, because the skill defined "paid" only that way. One added line in the skill fixed it ([pull request 72](https://github.com/omer-t/hops-ae-assignment/pull/72)): the answer now opens with 69 and gives 64 beside it. A general rule followed ([pull request 75](https://github.com/omer-t/hops-ae-assignment/pull/75)): when a question leaves something out, the agent says which reading it chose and gives the other number. The golden questions could not catch this, because they test the tables, not how the agent reads a question. Testing a live AI on every build is plan section 9, check 6.
- **Wrong-answer loop:** each reported wrong answer is traced to its root cause (metric definition, model, data, skill text or agent reasoning), fixed there, and a check is added: a golden question for a wrong number, a saved question to ask again for a misread one. The prototype includes one planted case: "How many teams have paid us?" is 69 from the billing table, but counting `credits_purchased` events gives 64. That is two errors that partly cancel: 8 paying teams whose event an ad blocker dropped are missing, and 3 teams whose only top-up was refunded are counted. A second case: mixing invited signups into the conversion base gives 10.3% instead of 8.2%, because invited signups join the base and their team's payment is counted again.
- Production: Google's MCP tools for BigQuery with an agent service account limited by IAM to `metrics` and `marts` (0022), plus the same skill and golden questions.

## Why

- Zero server code; we configure, not build.
- The restriction is enforced by what the agent can reach, which is stronger than a tool's parameter checks.
- The agent database is written only after every test passes (`make` stops on a failed `dbt build`), so agents never see numbers that failed a check.
- It mirrors production directly: restricted dataset + standard MCP tool + skill.

## What we give up

- No LLM-in-the-loop evaluation in the prototype: the golden questions test the data and the SQL an agent should write, not whether a given agent writes it. Section 9 check 7 (an agent answers them, plus real staff questions) covers that before committing.
- A `query_metric` tool with typed parameters. The agent writes SQL, guided by the skill.
- The skill's dates ("now is 27 April 2026") are fixed because the data is synthetic. In production the agent reads the build time.
- `agent.duckdb` is a full copy. At production size it is a dataset with IAM, not a copy.

## Likely challenges and our answers

- **"Your tests were green and the agent was still wrong. Why?"** The golden questions test the tables and the SQL an agent should write, not how the agent reads a question. Asked "How many teams have paid us?", its answer opened with 64, the teams that paid within 30 days of signup, and kept 69 in a caveat, because the skill defined "paid" only that way. The tables were right; the skill was ambiguous, and the first line is what people act on. One added line in the skill fixed it (pull request 72): the answer now opens with 69 and gives 64 beside it. That is why check 6, a live AI test on every build, is the next step.
- **"Walk us through a wrong answer."** The planted case above: someone asks how many teams paid, the agent counts purchase events and says 64. We trace it: the definition and the model are right (69, reconciled to billing), the data is incomplete by design (client events get blocked), so the root cause is the agent choosing an event over the paid column. The fix is rule 2 in the skill and the golden question, which now fails if the gap ever disappears or changes.
- **"The agent can write any SQL. How is that governed?"** It can only see pre-computed metric tables and two non-PII marts, read-only, with file access off. The definitions live in the metric tables, so it can slice them but not redefine them. The skill and golden questions catch misuse of the marts, and the answer must say when it left the metric tables.
- **"Why not only the metric tables?"** Then the agent can't answer the follow-up questions people use Amplitude for, and we would be testing a guard against a mistake it cannot make. Two marts with no PII is the smallest useful step.
- **"Why not your own tool with fixed parameters?"** It adds code to maintain for little gain at this size. The metrics are already defined in MetricFlow ([0006](0006-metrics-layer-roadmap.md)); if agents keep writing wrong SQL, the next step is a "query this metric" tool backed by it.
- **"How do you know the server is really read-only?"** We tried: a `create table`, `read_csv` on another file, `attach` of the raw database and turning the setting back on all fail with permission errors.

## If our assumptions are wrong

| Alternative assumption | Best choice then | Why |
|---|---|---|
| Agents often misuse the marts or the metric tables | A `query_metric` tool backed by the MetricFlow definitions ([0006](0006-metrics-layer-roadmap.md)) | Constrain what they can ask |
| Agent users need different access (support sees one customer, GTM sees all) | One service account per role, with BigQuery row access policies; the server passes through the asking user's identity | Access follows the person, not the agent |
| Hops' agents can't use MCP | Expose the same tables through a Hops integration | Transport changes, governance doesn't |
