.PHONY: generate build agent test demo

DBT = cd dbt && DBT_PROFILES_DIR=. dbt

generate:  ## raw tables into data/raw.duckdb, answer key into expected/
	python3 -m generator.generate

build: generate  ## dbt seeds, models and tests into data/warehouse.duckdb; fails if any number differs from the answer key
	$(DBT) build

agent: build  ## data/agent.duckdb: only the tables agents may read, written after every test passed
	rm -f data/agent.duckdb
	python3 -c "import duckdb; duckdb.connect().execute(open('agent/export.sql').read())"

test: agent  ## generator tests, the dbt build with its tests, then the golden questions
	python3 -m pytest generator -q
	python3 agent/golden.py

demo: agent  ## from nothing to answers: data, models, tests, then the golden questions as the agent sees them
	python3 agent/golden.py
