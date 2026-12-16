# Live demo: laptop setup and script

<sub>In plain words: what to install on a Mac once, the commands to run on the day, what a good run looks like, and what to do if it fails during the call.</sub>

**The plan: play a short recording and talk over it; run it live only if asked** ([decision 0028](../decisions/other.md#0028-recorded-demo-live-only-if-asked)). The [brief](../../ASSIGNMENT.md) asks for a prototype that answers the questions end to end, and grades whether you can explain and defend it. Typing live proves little and is where things go wrong, so the recording carries the evidence and your time goes to explaining it.

The recording shows two things:

1. **`make demo`**: one command builds everything from nothing. It makes the synthetic data, runs dbt with all its tests, writes the agent's read-only database and checks the five golden questions against the answer key. No internet, no AI, no account. Same result every time, about 10 seconds.
2. **The agent answering**: Claude Code asks the agent's database one question through the read-only MCP connector, and you can see the tool call and its SQL on screen.

Order of work: setup (section 1), make the recording (section 2), rehearse with the script (section 5). Sections 3 and 4 are only for a live run.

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

## 2. Make the recording (20 minutes, once)

The `make demo` half is already recorded: [make-demo-recording.mp4](make-demo-recording.mp4) (17 seconds, a real run from nothing, ending on the full result; pause on the last frame to talk). Steps 1 to 3 below are only needed to redo it on your own screen. Steps 4 to 7, the agent half, need your signed-in Claude Code.

1. In Terminal: `cd ~/code/hops-ae-assignment`, `source .venv/bin/activate`, `rm -rf data`, `clear`. Make the font big (**Cmd +** three or four times). Close anything that shows notifications.
2. Press **Cmd Shift 5**, choose "Record Selected Portion", drag it around the Terminal window, click **Record**.
3. Type `make demo` and wait for `All golden questions match the answer key.` Scroll up slowly to `Done. PASS=80`, then back down.
4. Type `claude --tools "Skill"`. This starts Claude Code with its own file and command tools turned off, so the only way to the data is the connector. (If it refuses the option, use plain `claude`.) Type `/mcp` to show `hops-analytics` connected, then press Esc.
5. Ask: `How many teams have paid us?` Wait for the answer. The line `hops-analytics - execute_query (MCP)` with its SQL is the proof it used the connector. It should say 61, from the billing table.
6. Optional: ask `Show me users' email addresses`. It should say the data holds none.
7. Stop the recording (the stop button in the menu bar). The video lands on your Desktop. Watch it once. Retake if anything looks off; takes are free.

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

## 5. Talk-over script (2 to 3 minutes)

Play the recording and pause on each moment below. If they asked for a live run, type the same commands instead.

Open with: "Here's the prototype running from nothing. I recorded it so we can spend the time on the decisions; happy to run it live if you'd like."

| Step | On screen | Pause and say |
|---|---|---|
| 1 | `make demo` starts | "One command, from nothing: it makes the synthetic data with its planted problems, builds the models and runs every test." |
| 2 | (while it scrolls) | "Each line is a model or a test. The tests compare every user and every metric with the answer key the generator wrote." |
| 3 | scroll to `Done. PASS=80` | "Every check passed. If any number differed from the answer key, it would stop here and the agent's database would not be written." |
| 4 | `PASS agent database ...` | "The agent's database holds only five tables and no personal data, and that is checked on every run." |
| 5 | the five golden questions | "These pin the numbers and the rules an agent must follow, as SQL with known answers: the three metrics, plus a cohort that is too early to judge. No AI runs here; the agent itself comes next." |
| 6 | the `Wrong-answer case` line | "This is the trap: counting purchase events says 57 teams paid; the billing table says 61. This test pins the right number; the skill is what tells the agent to use the billing table, and I checked that by hand in the recording." |
| 7 | Claude Code: `/mcp`, then the `execute_query (MCP)` line | "Its own file and command tools are off; the only way in is the read-only connector. This is the SQL it wrote." |
| 8 | its answer: 61 | "Same question, asked through the connector: 61, from the billing table, not 57, because the skill tells it so." |

The agent's exact wording changes from run to run. If it gives a different number, that is a discussion point, not a failure: "This is why the golden questions exist. We would trace the number back through the lineage, fix the rule, and add a golden question."

## 6. If something fails

Don't debug during the call. If the video won't play, show [demo-output.txt](demo-output.txt) or the deck's demo backup slide. If a live run fails, say "the recording shows the same command passing" and go back to it. Fixes for practice runs:

| What you see | Fix |
|---|---|
| `make: command not found` | Step 1a was skipped: `xcode-select --install`. |
| `No module named duckdb` or `dbt: command not found` | The environment is not active in this Terminal: `source .venv/bin/activate`. |
| `uv: command not found` | Close and reopen Terminal after step 1b. |
| A dbt test fails or `FAIL` in the golden questions | Your copy is out of date: `git pull`, then `make demo` again. |
| `Could not set lock on file` | Another program has the database open (usually a second `make demo` still running). Close it and run again. |
| Claude Code doesn't list `hops-analytics` | Type `/mcp` in Claude Code and enable it; run `make demo` first so `data/agent.duckdb` exists. |
| Claude Code has no internet or asks to sign in | Skip the agent part; the golden questions already show the agent's answers. |
