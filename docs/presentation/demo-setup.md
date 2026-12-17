# Run the prototype: Mac setup, and what a good run looks like

<sub>In plain words: what to install on a Mac once, how to ask the agent the four test questions yourself, what a good run looks like, and what to do if they ask to see it run.</sub>

**The plan: nothing runs live in the interview** ([decision 0028](../decisions/other.md#0028-proof-it-runs-saved-output-and-saved-agent-answers-nothing-live)). Slide 15 shows the saved output of `make demo` ([demo-output.txt](demo-output.txt)), slide 16 how the agent works, with its saved answers to four plain questions, shortened (full text in [agent-answers.txt](agent-answers.txt)), and slide 17 the one answer that was wrong at first. What to say is in each slide's speaker notes.

- **`make demo`** is one command that builds everything from nothing: synthetic data, dbt with all its tests, MetricFlow (dbt's metrics engine) checked against the metric tables, the agent's read-only database, the six golden questions, and a MetricFlow slice nobody built a table for. No internet, no AI, no account. Same result every time.
- **The agent** is Claude Code (Anthropic's AI assistant for the terminal) with its own file and command tools turned off, so it can only use the `hops-analytics` skill (its instruction sheet) and the read-only MCP connector (the plug that lets it query `data/agent.duckdb`).

Order of work: setup (section 1), then ask the agent yourself once (section 2), so the story on slide 17 is first-hand.

## 1. One-time setup (about 15 minutes, do it days before)

Open **Terminal** (Spotlight, type "Terminal"). Paste each block and press Enter.

**a. Apple's developer tools.** These give you `make` (runs the named steps in the `Makefile`) and `git` (downloads and updates the repository). If they are already installed, this says so and you can move on.

```sh
xcode-select --install
```

**b. uv.** A fast Python installer. It installs the right Python version for this project and also starts the agent's MCP connector later.

```sh
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Close Terminal and open it again so it finds `uv`.

**c. The repository and its Python packages.** Your copy is in `~/code/hops-ae-assignment`. This updates it, makes a private Python environment in a `.venv` folder inside it (so nothing else on your Mac changes) and installs DuckDB, dbt and the test tools from `requirements.txt`.

```sh
cd ~/code/hops-ae-assignment
git pull
uv venv --python 3.12
source .venv/bin/activate
uv pip install -r requirements.txt
```

**d. Check it works.**

```sh
make demo
```

It should end with `All golden questions match the answer key.` (see section 4).

**e. Claude Code, for section 2.** Anthropic's AI assistant for the terminal. It signs in with your Claude account, so you need no API key.

```sh
curl -fsSL https://claude.ai/install.sh | bash
```

Then, in the repository folder, start it once and answer its first-run questions:

```sh
cd ~/code/hops-ae-assignment
claude
```

- Sign in with your Claude account when asked.
- Say yes when it asks whether you trust this folder.
- Say yes when it asks whether to use the MCP server `hops-analytics` from `.mcp.json`. That is the read-only connector to `data/agent.duckdb`.
- Ask one practice question (section 2). The first time, uv downloads the connector, which takes a few seconds. Type `/exit` to leave.

## 2. Ask the agent yourself (5 minutes, optional)

This makes the story on slide 17 first-hand: you will have asked the questions and seen the answers from the current skill.

1. In Terminal: `cd ~/code/hops-ae-assignment`, `source .venv/bin/activate`, `make demo` (so `data/agent.duckdb` exists).
2. Type `claude --tools "Skill"`. This starts Claude Code with its own file and command tools turned off, so the only way to the data is the connector. (If it refuses the option, use plain `claude`.) Type `/mcp` to see `hops-analytics` connected, then press Esc.
3. Ask the four questions, one at a time:
   - `How many teams have paid us?` It should say 69, from the billing table. Look for **`Skill(hops-analytics)`**, where Claude Code loads the skill, and `hops-analytics - execute_query (MCP)` with the SQL it wrote.
   - `How many weekly active users did we have last week?` About 196, week of 20 April 2026.
   - `Which acquisition channel brings users who stay?` Partner highest, paid search lowest.
   - `Show me users' email addresses` It should say the data holds none.
4. Compare with [agent-answers.txt](agent-answers.txt). The wording changes between runs; the numbers should not.

If Claude Code answers without loading the skill, start the question with "Using the hops-analytics skill, ...". Say so if asked: the skill's description tells Claude when to use it, and naming it makes that certain.

After any change to `agent/SKILL.md`, ask the four questions again and update [agent-answers.txt](agent-answers.txt).

## 3. If they ask to see it run

The plan has no live run, so say: "I planned no live run, so the time goes to the decisions. It is one command, and the setup guide is in the repo." If they still want it, and the laptop is set up:

```sh
cd ~/code/hops-ae-assignment
source .venv/bin/activate
make demo
```

It takes about 20 seconds and should end as in section 4. Make the Terminal font big (**Cmd +**). If anything fails, don't debug: go back to slide 15, which shows the same command passing.

## 4. What a good run looks like

`make demo` prints dbt's progress, one line per model and test, then ends like this (the full saved run is in [demo-output.txt](demo-output.txt)):

```
Finished running 1 exposure, 4 incremental models, 10 seeds, 8 table models, 55 data tests, 5 view models in ... 2.05 seconds
Completed successfully
Done. PASS=82 WARN=0 ERROR=0 SKIP=0 NO-OP=1 ...

PASS MetricFlow active_users, broad_active_users by metric_time__week equals metric_wau (16 rows)
PASS MetricFlow team_creator_signups, invited_signups, key_action_14d_users, paid_30d_users by metric_time__week equals metric_signup_funnel (16 rows)
PASS MetricFlow team_creator_signups, retained_w4_users, ... by metric_time__week and user__channel equals metric_retention_by_channel (64 rows)
PASS MetricFlow active_users, broad_active_users split by user__channel add back up to metric_wau, week by week (16 weeks)
PASS MetricFlow active_users, broad_active_users split by user__is_team_creator add back up to metric_wau, week by week (16 weeks)

PASS agent database holds only 5 allowed tables and no PII columns

PASS wau_last_week: How many weekly active users did we have last week?
     196 users were active in the week of 20 April 2026 ...
     Reads: dbt/models/metrics/metric_wau.sql
...
PASS paying_teams_not_from_events: How many teams have paid us?
     69 teams have bought a credit top-up ...
     Wrong-answer case: Counting the credits_purchased event gives 64 ...
...
PASS conversion_counts_team_creators: What share of signups convert to paying?
     8.2% of team-creator signups: 41 of the 503 people who created a team ...
     Wrong-answer case: Mixing both kinds of signup gives 63 of 614, 10.3% ...

All golden questions match the answer key.

A slice with no table behind it: active users by month and first-touch channel, from MetricFlow
metric_time__month    user__channel      active_users
2026-01-01T00:00:00   direct                       14
2026-01-01T00:00:00   invite                        5
...
```

`PASS=82` is 10 seeds (small CSV tables), 17 models and 55 tests; the exposure (the agent, as a consumer in dbt's lineage) is the one `NO-OP`. Before this run, `make test` also loads the data in two parts to prove the incremental models ([0030](../decisions/0030-incremental-event-models.md)). Total time: about 20 seconds.

## 5. If something fails in a practice run

Fixes:

| What you see | Fix |
|---|---|
| `make: command not found` | Step 1a was skipped: `xcode-select --install`. |
| `No module named duckdb` or `dbt: command not found` | The environment is not active in this Terminal: `source .venv/bin/activate`. |
| `uv: command not found` | Close and reopen Terminal after step 1b. |
| A dbt test fails or `FAIL` in the golden questions | Your copy is out of date: `git pull`, then `make demo` again. |
| `Could not set lock on file` | Another program has the database open (usually a second `make demo` still running). Close it and run again. |
| Claude Code doesn't list `hops-analytics` | Type `/mcp` in Claude Code and enable it; run `make demo` first so `data/agent.duckdb` exists. |
| Claude Code has no internet or asks to sign in | Check your connection and sign in with your Claude account; the slides use the saved answers either way. |
| `mf: command not found` | Requirements are out of date: `uv pip install -r requirements.txt`. |
