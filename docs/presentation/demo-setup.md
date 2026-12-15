# Live demo: laptop setup and script

<sub>In plain words: what to install on a Mac once, the commands to run on the day, what a good run looks like, and what to do if it fails in front of the interviewers.</sub>

The demo has two parts. Only the first is needed.

1. **`make demo`** (needed). One command builds everything from nothing: it makes the synthetic data, runs dbt with all its tests, writes the agent's read-only database and checks the five golden questions against the answer key. No internet, no AI, no account. It gives the same result every time and takes about 10 seconds.
2. **Ask the agent** (optional, only if there is time). Claude Code reads the agent's database through the read-only MCP connector and answers a question in its own words. This is the part that shows "an agent answering", but its wording changes between runs and it needs internet and a login, so it is a bonus, not something the demo depends on.

The [brief](../../ASSIGNMENT.md) does not ask for a live demo. It asks for a prototype that answers three questions end to end. The demo is two or three minutes of proof that the prototype is real; the discussion is what counts.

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

## 2. On the day (2 minutes, before the call)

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

## 3. What success looks like

`make demo` prints dbt's progress, one line per model and test, then ends like this (the full saved run is in [demo-output.txt](demo-output.txt)):

```
Finished running 10 seeds, 9 table models, 54 data tests, 7 view models in ... 2.45 seconds
Completed successfully
Done. PASS=80 WARN=0 ERROR=0 SKIP=0 ...

PASS agent database holds only 5 allowed tables and no PII columns

PASS wau_last_week: How many weekly active users did we have last week?
     118 users were active in the week of 20 April 2026 ...
...
PASS paying_teams_not_from_events: How many teams have paid us?
     61 teams have bought a credit top-up ...
     Wrong-answer case: Counting the credits_purchased event gives 57 ...

All golden questions match the answer key.
```

`PASS=80` is 10 seeds (small CSV tables), 16 models and 54 tests. Total time: about 10 seconds.

## 4. Demo script (2 to 3 minutes)

| Step | Type | Point at and say |
|---|---|---|
| 1 | `make demo` | "One command, from nothing: it makes the synthetic data with its planted problems, builds the models and runs every test." |
| 2 | (while it scrolls) | "Each line is a model or a test. The tests compare every user and every metric with the answer key the generator wrote." |
| 3 | scroll to `Done. PASS=80` | "Every check passed. If any number differed from the answer key, it would stop here and the agent's database would not be written." |
| 4 | `PASS agent database ...` | "The agent's database holds only five tables and no personal data, and that is checked on every run." |
| 5 | the five golden questions | "These are the answers an agent gives: the three metrics, plus a cohort that is too early to judge." |
| 6 | the `Wrong-answer case` line | "This is the trap: counting purchase events says 57 teams paid; the billing ledger says 61. The skill tells the agent to use the ledger, and this test fails if that rule is lost." |
| 7 (optional) | in the Claude Code tab: `How many teams have paid us?` | "Same question, asked live through the read-only connector. It should say 61, from the ledger, not 57." |

If you have time for a second question: `Which acquisition channel brings users who stay?` It should name partner (about 25%) and say the ranking comes from synthetic data.

The agent's exact wording changes from run to run. If it gives a different number, that is a discussion point, not a failure: "This is why the golden questions exist. We would trace the number back through the lineage, fix the rule, and add a golden question."

## 5. If something fails live

Don't debug in front of them. Say "the same command passes in the repository; here is the saved run" and show [demo-output.txt](demo-output.txt) or the deck's demo backup slide. Fixes for afterwards, or before the call:

| What you see | Fix |
|---|---|
| `make: command not found` | Step 1a was skipped: `xcode-select --install`. |
| `No module named duckdb` or `dbt: command not found` | The environment is not active in this Terminal: `source .venv/bin/activate`. |
| `uv: command not found` | Close and reopen Terminal after step 1b. |
| A dbt test fails or `FAIL` in the golden questions | Your copy is out of date: `git pull`, then `make demo` again. |
| `Could not set lock on file` | Another program has the database open (usually a second `make demo` still running). Close it and run again. |
| Claude Code doesn't list `hops-analytics` | Type `/mcp` in Claude Code and enable it; run `make demo` first so `data/agent.duckdb` exists. |
| Claude Code has no internet or asks to sign in | Skip the agent part; the golden questions already show the agent's answers. |
