"""Tests for the generator: determinism, planted cases, key invariants, and that the key is recoverable from raw."""
import csv
import hashlib
import json
from pathlib import Path

import duckdb
import pytest

from generator import generate as g
from generator import reference

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    raw, key, meta = g.build(42)
    d = tmp_path_factory.mktemp("gen")
    g.write_duckdb(raw, d / "raw.duckdb")
    g.write_key(key, meta, d / "expected")
    return dict(raw=raw, key=key, con=duckdb.connect(str(d / "raw.duckdb"), read_only=True), dir=d)


def digest(key):
    return hashlib.sha256(json.dumps(key, sort_keys=True, default=str).encode()).hexdigest()


def test_deterministic(built):
    assert digest(g.build(42)[1]) == digest(built["key"])
    assert digest(g.build(7)[1]) != digest(built["key"])


def test_committed_key_matches_generator(built):
    """If this fails, run `make generate` and commit expected/ (the RNG or the generator changed)."""
    for f in built["dir"].joinpath("expected").iterdir():
        assert f.read_text() == (ROOT / "expected" / f.name).read_text(), f.name


def one(con, sql):
    return con.execute(sql).fetchone()[0]


def test_population_shape(built):
    c = built["con"]
    assert one(c, "select count(*) from app.users where email not like '%hops-internal%' and email not like '%gmail%'") > 0
    real = [r for r in built["key"]["user_truth.csv"] if not r["is_internal"] and r["is_team_creator"]]  # signups
    assert 600 <= len(real) <= 1000
    n = len(real)
    assert 0.12 <= sum(r["key_action_within_14d"] for r in real) / n <= 0.30
    assert 0.03 <= sum(r["paid_within_30d"] for r in real) / n <= 0.12


def test_duplicates_planted(built):
    assert one(built["con"], "select count(*) - count(distinct id) from rudderstack.tracks") > 20


def test_identity_cases(built):
    c = built["con"]
    # pre-signup anonymous visits exist, and every owner of one is later identified on that device
    assert one(c, "select count(*) from rudderstack.pages where user_id is null") > 1000
    unlinked = one(c, """select count(*) from (select distinct p.anonymous_id from rudderstack.pages p
        join read_csv_auto('expected/anonymous_page_owner.csv') o on o.page_id = p.id
        where o.true_user_id is not null
          and p.anonymous_id not in (select anonymous_id from rudderstack.identifies))""".replace(
        "expected/", str(built["dir"] / "expected") + "/"))
    assert unlinked == 0
    # one user on two devices
    assert one(c, "select count(*) from (select user_id from rudderstack.identifies group by 1 "
                  "having count(distinct anonymous_id) > 1)") > 20


def test_internal_and_test_users(built):
    c = built["con"]
    assert one(c, "select count(*) from app.users where email like '%@hops-internal.example'") == g.N_STAFF
    assert one(c, "select count(*) from app.teams where is_test") == g.N_QA
    internal = [r for r in built["key"]["user_truth.csv"] if r["is_internal"]]
    assert len(internal) == g.N_STAFF + g.N_QA


def test_dropped_client_purchase_event(built):
    gap = {r["event"]: r for r in built["key"]["event_gaps.csv"]}["credits_purchased"]
    assert gap["delivered_distinct"] < gap["true_events"]
    assert one(built["con"], "select count(*) from billing.credit_purchases") == gap["true_events"]


def test_refunded_first_topup(built):
    c = built["con"]
    assert one(c, "select count(*) from billing.credit_purchases where amount_refunded >= amount_cents") >= 1
    assert one(c, "select count(*) from billing.credit_ledger where entry_type = 'refund'") >= 1


def test_ledger_reconciles(built):
    c = built["con"]
    bad = one(c, """select count(*) from app.teams t join (select team_id, sum(credits) s
                    from billing.credit_ledger group by 1) l on l.team_id = t.id where t.credit_balance <> l.s""")
    assert bad == 0
    # every AI event has a consumption entry (source = run_id), nothing else consumes credits
    assert one(c, "select count(*) from billing.credit_ledger where entry_type='consumption'") == one(
        built["con"], "select count(distinct run_id) from rudderstack.tracks where run_id is not null")


def test_key_invariants(built):
    for r in built["key"]["signup_funnel.csv"]:
        assert r["key_action_14d_users"] <= r["team_creator_signups"]
        assert r["paid_in_order_30d_users"] <= r["key_action_14d_users"]
    for r in built["key"]["wau.csv"]:
        assert r["wau"] <= r["broad_wau"]
    ret = built["key"]["retention_by_channel.csv"]
    for wk in {r["cohort_week_start"] for r in ret}:
        cell = [r for r in ret if r["cohort_week_start"] == wk]
        assert sum(r["team_creator_signups"] for r in cell) == next(
            f["team_creator_signups"] for f in built["key"]["signup_funnel.csv"] if f["cohort_week_start"] == wk)
    assert sum(1 for r in built["key"]["signup_funnel.csv"] if r["is_cohort_complete"]) == 11


def test_usage_revenue_never_exceeds_bookings(built):
    rows = [r for r in built["key"]["user_truth.csv"]]
    assert any(float(r["usage_revenue_usd_30d"]) > 0 for r in rows)
    for r in rows:
        assert float(r["usage_revenue_usd_30d"]) <= float(r["bookings_usd_30d"]) + 0.005


def test_channel_rule_matches_construction(built):
    """The channel in the key comes from classify_touch on the first page view; check a few known inputs."""
    assert reference.classify_touch("Google", "CPC", "https://www.google.com/") == "paid_search"
    assert reference.classify_touch(None, None, "https://www.google.com/") == "organic"
    assert reference.classify_touch(None, None, "") == "direct"


def test_key_recoverable_from_raw(built):
    """Independent SQL over the noisy raw tables must reproduce WAU and paid counts in the key."""
    c = built["con"]
    cat = reference.event_catalog()
    meaningful = ",".join(f"'{k}'" for k, v in cat.items() if v["meaningful"])
    wau = dict(c.execute(f"""
        with e as (select distinct on (id) id, user_id, "timestamp" ts from rudderstack.tracks
                   where event in ({meaningful}) and user_id is not null)
        select date_trunc('week', ts)::date::varchar wk, count(distinct user_id) from e
        join app.users u on u.id = e.user_id join app.teams t on t.id = u.team_id
        where u.email not like '%@hops-internal.example' and not t.is_test group by 1""").fetchall())
    for r in built["key"]["wau.csv"]:
        assert wau.get(r["week_start"], 0) == r["wau"], r["week_start"]
    paid = one(c, """select count(*) from app.users u join app.teams t on t.id = u.team_id
        where u.email not like '%@hops-internal.example' and not t.is_test and u.role = 'owner' and exists (
          select 1 from billing.credit_purchases p where p.team_id = t.id and p.status = 'succeeded'
            and not (p.amount_refunded >= p.amount_cents and p.refunded_at <= p.created_at + interval 14 day)
            and p.created_at <= u.created_at + interval 30 day)""")
    assert paid == sum(r["paid_within_30d"] for r in built["key"]["user_truth.csv"] if not r["is_internal"])


def test_invited_members(built):
    """Members join teams from invites, pay nothing themselves, and the funnel splits team-creator and invited signups."""
    c = built["con"]
    assert one(c, "select count(*) from app.users where role = 'member'") >= 150
    assert one(c, "select count(*) from (select team_id from app.users group by 1 having count(*) > 1)") >= 120  # about a fifth of teams
    assert one(c, "select count(*) from app.users u join app.teams t on t.id = u.team_id "
                  "where u.role = 'owner' and t.owner_user_id <> u.id") == 0
    rows = built["key"]["user_truth.csv"]
    assert not any(r["paid_within_30d"] for r in rows if not r["is_team_creator"])
    creators = sum(1 for r in rows if r["is_team_creator"] and not r["is_internal"])
    assert sum(r["team_creator_signups"] for r in built["key"]["signup_funnel.csv"]) == creators
    invited = sum(1 for r in rows if not r["is_team_creator"] and not r["is_internal"])
    assert sum(r["invited_signups"] for r in built["key"]["signup_funnel.csv"]) == invited
