# Demo: laptop setup and script

<sub>In plain words: what to install on a Mac once, the commands to run on the day, what a good run looks like, and what to do if it fails during the call.</sub>

**The plan: the saved output of `make demo` is shown on slide 20 as proof it runs. Seeing the agent answer is optional: live, recorded or none, decided before the interview** ([decision 0028](../decisions/other.md#0028-proof-it-runs-saved-output-and-saved-agent-answers-nothing-live)). The [brief](../../ASSIGNMENT.md) asks for a prototype that answers the questions end to end, and asks me to explain and defend it. Typing live proves little and is where things go wrong.

There are two parts; only the first is always shown:

1. **`make demo`, shown as its saved text output** ([demo-output.txt](demo-output.txt), shown on slide 20). One command builds everything from nothing: synthetic data, dbt with all its tests, MetricFlow checked against the metric tables, the agent's read-only database, the six golden questions, and a MetricFlow slice nobody built a table for. No internet, no AI, no account. Same result every time. Text is enough here: every line is a check that passed.
2. **The agent answering (optional: live, recorded or none)**: Claude Code with its own file and command tools turned off. On screen you see it **load the `hops-analytics` skill**, then call the read-only MCP connector with the SQL it wrote. That shows the skill being used, which the golden questions alone cannot. A saved run of four questions is in [agent-answers.txt](agent-answers.txt) (slide 27), so the answers can be shown even if no agent runs on the day.

Order of work: setup (section 1), record the agent (section 2), rehearse with the script (section 5). Sections 3 and 4 are only for a live run.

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

It should end with `All golden questions match the answer key.` (see section 3).

**e. Claude Code, for the optional agent part.** Anthropic's AI assistant for the terminal. It signs in with your Claude account, so you need no API key.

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
- Ask one practice question (section 4). The first time, uv downloads the connector, which takes a few seconds. Type `/exit` to leave.

## 2. Record the agent (15 minutes, once; do it even if you won't show it)

This is the hand-checked run that the README and the slides refer to. Showing it in the interview stays optional.

The `make demo` half needs no recording: show [demo-output.txt](demo-output.txt). Only the agent half is recorded, on your Mac with your signed-in Claude Code.

1. In Terminal: `cd ~/code/hops-ae-assignment`, `source .venv/bin/activate`, `make demo` (so `data/agent.duckdb` exists), then `clear`. Make the font big (**Cmd +** three or four times). Close anything that shows notifications.
2. Press **Cmd Shift 5**, choose "Record Selected Portion", drag it around the Terminal window, click **Record**.
3. Type `claude --tools "Skill"`. This starts Claude Code with its own file and command tools turned off, so the only way to the data is the connector. (If it refuses the option, use plain `claude`.) Type `/mcp` to show `hops-analytics` connected, then press Esc.
4. Ask: `How many teams have paid us?` Wait for the answer. Two lines are the proof: **`Skill(hops-analytics)`**, where Claude Code loads the skill, and `hops-analytics - execute_query (MCP)` with the SQL it wrote. It should say 69, from the billing table, and not 64.
5. Optional: ask `Show me users' email addresses`. It should say the data holds none.
6. Stop the recording (the stop button in the menu bar). The video lands on your Desktop. Watch it once. Retake if the skill line is missing or anything looks off; takes are free.

If Claude Code answers without loading the skill, start the question with "Using the hops-analytics skill, ...". Say so if asked: the skill's description tells Claude when to use it, and naming it makes that certain.

Keep the video on your laptop and in the cloud (for example Google Drive), and put it next to the deck before the call.

## 3. If they ask for a live run: before the call (2 minutes)

```sh
cd ~/code/hops-ae-assignment
source .venv/bin/activate
make demo
clear
```

Running it once beforehand proves the laptop is ready. Then:

- Make the Terminal font big: press **Cmd +** three or four times.
- Open [demo-output.txt](demo-output.txt) in a second window or a browser tab as the fallback.
- If you plan the agent part, open a second Terminal tab (**Cmd T**), run `cd ~/code/hops-ae-assignment && claude`, and leave it waiting.
- Close Slack, mail and anything that pops up notifications.

## 4. What a good run looks like

`make demo` prints dbt's progress, one line per model and test, then ends like this (the full saved run is in [demo-output.txt](demo-output.txt)):

```
Finished running 1 exposure, 4 incremental models, 10 seeds, 8 table models, 55 data tests, 5 view models in ... 2.05 seconds
Completed successfully
Done. PASS=82 WARN=0 ERROR=0 SKIP=0 NO-OP=1 ...

PASS MetricFlow active_users, broad_active_users by metric_time__week equals metric_wau (16 rows)
PASS MetricFlow team_creator_signups, invited_signups, key_action_14d_users, paid_30d_users by metric_time__week equals metric_signup_funnel (16 rows)
PASS MetricFlow team_creator_signups, retained_w4_users, ... by metric_time__week and user__channel equals metric_retention_by_channel (64 rows)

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

## 5. Talk-over script (about 3 minutes, about 5 with the agent step)

Show [demo-output.txt](demo-output.txt) (slide 20), pausing on each moment below. Steps 7 and 8 are only for the agent step, live or recorded.

Open with: "Here's the prototype's output from one command, run from nothing. I'll show it as text so we can spend the time on the decisions; happy to run it live if you'd like."

| Step | On screen | Pause and say |
|---|---|---|
| 1 | `Done. PASS=82` | "One command made the data, built every model and ran every test. If any number differed from the answer key, it would stop here and the agent's database would not be written." |
| 2 | the three `PASS MetricFlow` lines | "The three metrics are also defined once in MetricFlow, dbt's metrics engine, and every build checks it gives exactly the numbers of the tested tables." |
| 3 | `PASS agent database ...` | "The agent's database holds only five tables and no personal data, checked on every run." |
| 4 | the golden questions and their `Reads:` lines | "These pin the numbers and rules an agent must follow, as SQL with known answers, and each names the dbt model it reads, so you can follow it back through the lineage. No AI runs here." |
| 5 | the `Wrong-answer case` line | "This is the trap: counting purchase events says 64 teams paid; the billing table says 69. This test pins the right number." |
| 6 | the MetricFlow slice at the end | "Active users by month and channel: nobody built a table for this. MetricFlow writes the SQL from the one definition. Invite is its own channel: teammates who joined through an invite link." |
| 7 | only with the agent step: `Skill(hops-analytics)` | "Claude loads the skill first. That's where the rules live: metrics first, paid never from events, check if a cohort is complete." |
| 8 | only with the agent step: `execute_query (MCP)` and the answer, 69 | "Its own file and command tools are off; the only way in is the read-only connector. This is the SQL it wrote: 69, from the billing table, not 64, because the skill tells it so." |

The agent's exact wording changes from run to run. If it gives a different number, that is a discussion point, not a failure: "This is why the golden questions exist. We would trace the number back through the lineage, fix the rule, and add a golden question."

## 6. If something fails

Don't debug during the call. If the video won't play, the golden questions in [demo-output.txt](demo-output.txt) already show the answers. If a live run fails, say "the saved output shows the same command passing" and go back to it. Fixes for practice runs:

| What you see | Fix |
|---|---|
| `make: command not found` | Step 1a was skipped: `xcode-select --install`. |
| `No module named duckdb` or `dbt: command not found` | The environment is not active in this Terminal: `source .venv/bin/activate`. |
| `uv: command not found` | Close and reopen Terminal after step 1b. |
| A dbt test fails or `FAIL` in the golden questions | Your copy is out of date: `git pull`, then `make demo` again. |
| `Could not set lock on file` | Another program has the database open (usually a second `make demo` still running). Close it and run again. |
| Claude Code doesn't list `hops-analytics` | Type `/mcp` in Claude Code and enable it; run `make demo` first so `data/agent.duckdb` exists. |
| Claude Code has no internet or asks to sign in | Skip the agent part; the golden questions already show the answers an agent must give. |
| `mf: command not found` | Requirements are out of date: `uv pip install -r requirements.txt`. |
