.PHONY: generate test

generate:  ## raw tables into data/raw.duckdb, answer key into expected/
	python3 -m generator.generate

test:  ## generator tests (more targets arrive with dbt and the agent)
	python3 -m pytest generator -q
