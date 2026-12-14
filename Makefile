.PHONY: generate build test

DBT = cd dbt && DBT_PROFILES_DIR=. dbt

generate:  ## raw tables into data/raw.duckdb, answer key into expected/
	python3 -m generator.generate

build: generate  ## dbt seeds, models and tests into data/warehouse.duckdb; fails if any number differs from the answer key
	$(DBT) build

test: build  ## generator tests, then the dbt build with its tests
	python3 -m pytest generator -q
