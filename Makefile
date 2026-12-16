.PHONY: generate build incremental agent metricflow test demo

# Use the project's own Python environment when there is one, so make works without activating it first.
export PATH := $(CURDIR)/.venv/bin:$(PATH)

DBT = cd dbt && DBT_PROFILES_DIR=. dbt

generate:  ## raw tables into data/raw.duckdb, answer key into expected/
	python3 -m generator.generate

build: generate  ## dbt seeds, models and tests into data/warehouse.duckdb; fails if any number differs from the answer key
	$(DBT) build --full-refresh  # the data is regenerated each run, so rebuild the incremental models too; a stale warehouse file can't break it

incremental: generate  ## proves the incremental event models: load all but the last two weeks, then the rest, then every test
	rm -f data/warehouse.duckdb
	$(DBT) seed
	$(DBT) run --vars '{received_before: "2026-04-13"}'
	$(DBT) build

agent: build  ## data/agent.duckdb: only the tables agents may read, written after every test passed
	rm -f data/agent.duckdb
	python3 -c "import duckdb; duckdb.connect().execute(open('agent/export.sql').read())"

metricflow: build  ## the three metrics defined in MetricFlow must equal the tested metric tables, row by row
	cd dbt && DBT_PROFILES_DIR=. python3 check_metricflow.py

test: incremental agent metricflow  ## generator tests, the incremental check, the dbt build with its tests, MetricFlow, then the golden questions
	python3 -m pytest generator -q
	python3 agent/golden.py

demo: agent metricflow  ## from nothing to answers: data, models, tests, MetricFlow, the golden questions as the agent sees them, then a slice nobody built a table for
	python3 agent/golden.py
	@echo "\nA slice with no table behind it: active users by month and first-touch channel, from MetricFlow"
	@cd dbt && DBT_PROFILES_DIR=. mf query --metrics active_users --group-by metric_time__month,user__channel --order metric_time__month,user__channel
