"""MetricFlow gives the same numbers as the tested metric tables (decision 0006).

`make metricflow` runs this from dbt/. It asks MetricFlow for each metric by signup or activity week
(and channel), then compares every row with the hand-built table, which the answer-key tests already
prove. A week or cell with nobody in it has no MetricFlow row, so it counts as zero.

A slice no table holds has nothing to be compared with row by row. So the second part checks that such
a slice still adds up: active users split by a user attribute, summed per week, must equal the tested
weekly totals, because every user has exactly one channel and one kind of signup. A join that drops or
doubles users would break this.
"""
import csv
import subprocess
import sys
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parent.parent
CHECKS = [
    ("metric_wau", ["active_users", "broad_active_users"], ["metric_time__week"],
     "select week_start, wau, broad_wau from metrics.metric_wau"),
    ("metric_signup_funnel", ["team_creator_signups", "invited_signups", "key_action_14d_users", "paid_30d_users"],
     ["metric_time__week"],
     """select cohort_week_start, team_creator_signups, invited_signups, key_action_14d_users,
               paid_in_order_30d_users + paid_out_of_order_30d_users from metrics.metric_signup_funnel"""),
    ("metric_retention_by_channel",
     ["team_creator_signups", "retained_w4_users", "paid_30d_users", "usage_revenue_usd_30d"],
     ["metric_time__week", "user__channel"],
     """select cohort_week_start, channel, team_creator_signups, retained_w4_users, paid_30d_users, usage_revenue_usd_30d
        from metrics.metric_retention_by_channel"""),
]
SPLITS = ["user__channel", "user__is_team_creator"]  # attributes people slice by; each user has one value


def norm(v):
    return round(float(v or 0), 2)


# MetricFlow first: it opens the warehouse file itself, and DuckDB allows one writer at a time.
for table, metrics, group_by, _ in CHECKS:
    subprocess.run(["mf", "query", "--metrics", ",".join(metrics), "--group-by", ",".join(group_by),
                    "--csv", str(ROOT / f"data/metricflow_{table}.csv")], check=True)
for dim in SPLITS:
    subprocess.run(["mf", "query", "--metrics", "active_users,broad_active_users", "--group-by", f"metric_time__week,{dim}",
                    "--csv", str(ROOT / f"data/metricflow_split_{dim}.csv")], check=True)

con = duckdb.connect(str(ROOT / "data/warehouse.duckdb"), read_only=True)
failures = 0
for table, metrics, group_by, sql in CHECKS:
    out = ROOT / f"data/metricflow_{table}.csv"
    mf = {tuple(r[g][:10] if g.startswith("metric_time") else r[g] for g in group_by): tuple(norm(r[m]) for m in metrics) for r in csv.DictReader(open(out))}
    zero = tuple(0.0 for _ in metrics)
    rows = {tuple(str(v) for v in r[:len(group_by)]): tuple(norm(v) for v in r[len(group_by):])
            for r in con.execute(sql).fetchall()}
    diffs = {k: (v, mf.get(k, zero)) for k, v in rows.items() if v != mf.get(k, zero)}
    diffs |= {k: (None, v) for k, v in mf.items() if k not in rows and v != zero}
    failures += bool(diffs)
    print(f"{'FAIL' if diffs else 'PASS'} MetricFlow {', '.join(metrics)} by {' and '.join(group_by)} "
          f"{'differs from' if diffs else 'equals'} {table} ({len(rows)} rows){': ' + str(diffs) if diffs else ''}")

wau = {str(r[0]): (norm(r[1]), norm(r[2])) for r in con.execute("select week_start, wau, broad_wau from metrics.metric_wau").fetchall()}
for dim in SPLITS:
    total = {}
    for r in csv.DictReader(open(ROOT / f"data/metricflow_split_{dim}.csv")):
        week = r["metric_time__week"][:10]
        a, b = total.get(week, (0.0, 0.0))
        total[week] = (a + norm(r["active_users"]), b + norm(r["broad_active_users"]))
    diffs = {k: (wau.get(k), total.get(k)) for k in wau.keys() | total.keys() if wau.get(k, (0.0, 0.0)) != total.get(k, (0.0, 0.0))}
    failures += bool(diffs)
    print(f"{'FAIL' if diffs else 'PASS'} MetricFlow active_users, broad_active_users split by {dim} "
          f"{'do not add' if diffs else 'add'} back up to metric_wau, week by week ({len(wau)} weeks){': ' + str(diffs) if diffs else ''}")
sys.exit(1 if failures else 0)
