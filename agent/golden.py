"""Run the golden questions against the agent's database and fail if any answer differs.

The database is opened read-only, exactly as the agent's MCP server opens it. Before the
questions, it checks that the database holds only the tables the agent is allowed to read.
"""
import re
import sys
from decimal import Decimal
from pathlib import Path

import duckdb
import yaml

ROOT = Path(__file__).resolve().parent.parent
ALLOWED_TABLES = {
    "metrics.metric_wau", "metrics.metric_signup_funnel", "metrics.metric_retention_by_channel",
    "marts.dim_users", "marts.fct_events",
}
PII_COLUMNS = {"email", "first_name", "last_name", "name", "anonymous_id", "ip", "context_ip"}


def rows(con, sql):
    """The query's rows as dicts, numbers rounded to 3 decimals so the YAML can state them plainly."""
    cur = con.execute(sql)
    names = [d[0] for d in cur.description]
    norm = lambda v: round(float(v), 3) if isinstance(v, (float, Decimal)) else v
    return [{n: norm(v) for n, v in zip(names, r)} for r in cur.fetchall()]


def models_read(sql):
    """The dbt models a query reads: agent tables keep their dbt schema and model name (agent/export.sql)."""
    return sorted({f"dbt/models/{schema}/{table}.sql" for schema, table in re.findall(r"\b(metrics|marts)\.(\w+)", sql)})


def main():
    con = duckdb.connect(str(ROOT / "data/agent.duckdb"), read_only=True)
    failures = 0

    tables = {f"{s}.{t}" for s, t in con.execute(
        "select table_schema, table_name from information_schema.tables").fetchall()}
    columns = {c for (c,) in con.execute("select distinct column_name from information_schema.columns").fetchall()}
    if tables != ALLOWED_TABLES or columns & PII_COLUMNS:
        print(f"FAIL agent database: tables {sorted(tables ^ ALLOWED_TABLES)}, PII columns {sorted(columns & PII_COLUMNS)}")
        failures += 1
    else:
        print(f"PASS agent database holds only {len(tables)} allowed tables and no PII columns\n")

    for q in yaml.safe_load((ROOT / "agent/golden_questions.yml").read_text()):
        got = rows(con, q["sql"])
        ok = got == q["expected"]
        if "wrong_sql" in q:  # the planted wrong answer must stay wrong, or the story is stale
            ok = ok and rows(con, q["wrong_sql"]) == q["wrong_expected"]
        failures += not ok
        print(f"{'PASS' if ok else 'FAIL'} {q['id']}: {q['question']}")
        print(f"     {q['answer'].strip()}")
        print(f"     Reads: {', '.join(models_read(q['sql']))}")
        if "wrong_sql" in q:
            print(f"     Wrong-answer case: {q['pitfall'].strip()}")
        if not ok:
            print(f"     expected {q['expected']}\n     got      {got}")
        print()

    print(f"{failures} failed" if failures else "All golden questions match the answer key.")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
