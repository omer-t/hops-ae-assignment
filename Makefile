.PHONY: generate build incremental agent metricflow test demo view

# Use the project's own Python environment when there is one, so make works without activating it first.
# Called by full path, because macOS's make 3.81 ignores a PATH set here when it runs simple commands.
BIN := $(if $(wildcard $(CURDIR)/.venv/bin/python3),$(CURDIR)/.venv/bin/,)

DBT = cd dbt && DBT_PROFILES_DIR=. $(BIN)dbt

generate:  ## raw tables into data/raw.duckdb, answer key into expected/
	$(BIN)python3 -m generator.generate

build: generate  ## dbt seeds, models and tests into data/warehouse.duckdb; fails if any number differs from the answer key
	$(DBT) build --full-refresh  # the data is regenerated each run, so rebuild the incremental models too; a stale warehouse file can't break it

incremental: generate  ## proves the incremental event models: load all but the last two weeks, then the rest, then every test
	rm -f data/warehouse.duckdb
	$(DBT) seed
	$(DBT) run --vars '{received_before: "2026-04-13"}'
	$(DBT) build

agent: build  ## data/agent.duckdb: only the tables agents may read, written after every test passed
	rm -f data/agent.duckdb
	$(BIN)python3 -c "import duckdb; duckdb.connect().execute(open('agent/export.sql').read())"

metricflow: build  ## the three metrics defined in MetricFlow must equal the tested metric tables, row by row, and a split by channel must add back up
	cd dbt && PATH="$(BIN):$$PATH" DBT_PROFILES_DIR=. $(BIN)python3 check_metricflow.py  # it calls mf

test: incremental agent metricflow  ## generator tests, the incremental check, the dbt build with its tests, MetricFlow, then the golden questions
	$(BIN)python3 -m pytest generator -q
	$(BIN)python3 agent/golden.py

demo: agent metricflow  ## from nothing to answers: data, models, tests, MetricFlow, the golden questions as the agent sees them, then a slice nobody built a table for
	$(BIN)python3 agent/golden.py
	@echo "\nA slice with no table behind it: active users by month and first-touch channel, from MetricFlow"
	@cd dbt && DBT_PROFILES_DIR=. $(BIN)mf query --metrics active_users --group-by metric_time__month,user__channel --order metric_time__month,user__channel

view:  ## browse every model's table in DuckDB's built-in viewer (opens the browser; the warehouse is attached read-only, the viewer keeps its own state in memory; press Enter to stop). Run make demo first.
	@$(BIN)python3 -c "import duckdb; c = duckdb.connect(); c.execute(\"ATTACH 'data/warehouse.duckdb' AS warehouse (READ_ONLY)\"); c.execute('CALL start_ui()'); input('DuckDB viewer open in your browser (http://localhost:4213). Press Enter here to stop it.')"
