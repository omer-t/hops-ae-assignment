"""Synthetic data for the Hops prototype: simulate a clean world, derive the answer key from it,
then write RudderStack-shaped raw tables with a few planted messy cases (decisions 0011, 0020).
Some teams get invited members, drawn from their own random streams so every other row stays the same.

    python3 -m generator.generate            # writes data/raw.duckdb and expected/*.csv

All times are integer epoch seconds (UTC). Fixed seed, standard library + DuckDB only.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import random
import tempfile
from collections import defaultdict
from pathlib import Path

from . import reference

ROOT = Path(__file__).resolve().parent.parent
DAY = 86400
START = int(dt.datetime(2026, 1, 5, tzinfo=dt.timezone.utc).timestamp())  # a Monday
WEEKS = 16
CUTOFF = START + WEEKS * 7 * DAY  # the warehouse snapshot is taken here
N_VISITORS, N_STAFF, N_QA = 3000, 12, 3
P_INVITE_ACCEPTED = 0.8  # share of teammate_invited events after which the teammate joins
MULTI_MEMBER_TEAMS = 150  # assumption: about a fifth of teams have more than one person (no Hops figure)
FREE_CREDITS, PACK_CREDITS, PACK_CENTS = 5000, 20000, 2000  # 20,000 credits for $20
AI_COST = {"agent_run": [300, 600, 1000, 1500], "skill_run": [100, 200, 400]}
# channel: (share of visitors, signup rate, chance a signup is an "AI user")
CHANNELS = {"paid_search": (0.30, 0.15, 0.15), "organic": (0.30, 0.25, 0.22),
            "direct": (0.20, 0.35, 0.22), "partner": (0.20, 0.35, 0.35)}
SITE = "https://www.hops-demo.example"
FIRST = ["Ana", "Ben", "Chen", "Dara", "Eli", "Fatima", "Gus", "Hana", "Ivan", "Jia", "Kofi", "Lena"]
LAST = ["Alvarez", "Brown", "Chen", "Dubois", "Evans", "Fischer", "Gupta", "Haddad", "Ito", "Jones", "Kim", "Lopez"]
UAS = ["Mozilla/5.0 (Macintosh) Safari/605.1.15", "Mozilla/5.0 (Windows NT 10.0) Chrome/124.0",
       "Mozilla/5.0 (iPhone; CPU iPhone OS 17_4) Mobile/15E148"]


def draw_t(rng, anchor, d):
    """A time d days after anchor, >=30 s away from any day boundary relative to the anchor and from
    UTC midnight, so day/week truth stays unambiguous after the (tiny) delivery delays."""
    while True:
        t = anchor + d * DAY + rng.randint(30, DAY - 30)
        if 30 <= t % DAY <= DAY - 30:
            return t


def rid(rng, prefix):
    return f"{prefix}_{rng.getrandbits(48):012x}"


def week_of(t):
    return (t - START) // (7 * DAY)


# ---------------------------------------------------------------- 1. the clean world

def simulate(seed):
    rng = random.Random(seed)
    users, teams, devices, pages, events, identifies, purchases, ledger = {}, {}, [], [], [], [], [], []

    def device(kind="web"):
        d = dict(anon=f"{rng.getrandbits(128):032x}", ua=UAS[2] if kind == "mobile" else rng.choice(UAS[:2]),
                 ip=f"203.0.113.{rng.randint(1, 254)}")
        devices.append(d)
        return d

    def add_user(kind, ts, domain, dev):
        first, last = rng.choice(FIRST), rng.choice(LAST)
        uid, tid = rid(rng, "usr"), rid(rng, "team")
        u = dict(id=uid, team=tid, kind=kind, signup=ts, first=first, last=last, devices=[dev], persona="dormant",
                 email=f"{first}.{last}{len(users)}@{domain}".lower(), channel=None, last_touch=(None, None, None),
                 second_device_ts=None, key_day=None, internal=kind in ("staff", "qa"), role="owner")
        users[uid] = u
        teams[tid] = dict(id=tid, owner=uid, created=ts, is_test=kind == "qa", name=f"{first}'s team")
        return u

    # visitors and their pre-signup page views
    for _ in range(N_VISITORS):
        ch = rng.choices(list(CHANNELS), [c[0] for c in CHANNELS.values()])[0]
        t0 = START + int((CUTOFF - START - 12 * 3600) * rng.random() ** 0.9)
        converts = rng.random() < CHANNELS[ch][1]
        sessions = [(t0, ch)]
        if rng.random() < 0.3:
            t1 = t0 + rng.randint(DAY, 9 * DAY)
            if t1 < CUTOFF - 7200:
                sessions.append((t1, rng.choice(["direct", "organic", ch])))
        plist = []
        for ts, sch in sessions:
            src = med = camp = None
            ref = ""
            if sch == "paid_search":
                src, med, camp, ref = "google", "cpc", rng.choice(["brand", "generic"]), "https://www.google.com/"
            elif sch == "partner":
                src, med, camp = "acme-partners", "partner", "co-marketing"
            elif sch == "organic":
                ref = rng.choice(["https://www.google.com/", "https://www.bing.com/"])
            paths = ["/"] + rng.sample(["/pricing", "/features", "/docs", "/agents"], rng.randint(0, 2))
            tt, rows = ts, []
            for i, p in enumerate(paths):
                rows.append((tt, p, (ref, src, med, camp) if i == 0 else ("", None, None, None)))
                tt += rng.randint(8, 120)
            plist.append(rows)
        signup = None
        if converts:
            plist[-1].append((plist[-1][-1][0] + rng.randint(8, 120), "/signup", ("", None, None, None)))
            signup = plist[-1][-1][0] + rng.randint(30, 240)
            if signup > CUTOFF - 600:
                converts = False
        dev = device("web" if rng.random() < 0.85 else "mobile")
        multi = converts and len(sessions) > 1 and signup < CUTOFF - 8 * DAY and rng.random() < 0.3
        dev_b = device("mobile") if multi else None  # first touch on a phone, signup later on another device
        u = None
        if converts:
            u = add_user("visitor", signup, rng.choice(["acme-co.example", "gmail.com", "northwind.example"]), dev)
            u["channel"] = sessions[0][1]
            u["last_touch"] = plist[-1][0][2][1:]
            if multi:
                u["devices"].append(dev_b)
                u["second_device_ts"] = draw_t(rng, signup, rng.randint(1, 5))
        for si, rows in enumerate(plist):
            for t, p, (ref, src, med, camp) in rows:
                pages.append(dict(t=t, dev=dev_b if (multi and si == 0) else dev, path=p, ref=ref, src=src, med=med,
                                  camp=camp, user=None, owner=u["id"] if u else None))

    # internal staff and QA sandbox users (excluded from every metric)
    for i in range(N_STAFF):
        add_user("staff", START + rng.randint(0, 5 * 7 * DAY), "hops-internal.example", device())
    for i in range(N_QA):
        add_user("qa", START + rng.randint(0, 5 * 7 * DAY), "gmail.com", device())

    # personas, key day, will_pay
    for u in users.values():
        if u["internal"]:
            u["persona"] = "internal"
            continue
        p_ai = CHANNELS[u["channel"]][2]
        r = rng.random()
        u["persona"] = "ai" if r < p_ai else "chat" if r < p_ai + 0.25 else "dormant"
        if u["persona"] == "ai":
            u["key_day"] = min(int(rng.expovariate(1 / 2.5)), 13) if rng.random() < 0.88 else rng.randint(14, 24)
        teams[u["team"]]["will_pay"] = rng.random() < (0.55 if u["persona"] == "ai" else 0.015)
    for t in teams.values():
        t.setdefault("will_pay", t["is_test"] or users[t["owner"]]["kind"] == "staff")

    # activity
    for u in users.values():
        gen_activity(rng, u, events, pages)
        identifies.append(dict(t=u["signup"] + 1, user=u["id"], dev=u["devices"][0]))
        events.append(dict(t=u["signup"] + rng.randint(2, 5), name="signup_completed", user=u["id"],
                           dev=u["devices"][0], props={}))
        if u["second_device_ts"]:
            identifies.append(dict(t=u["second_device_ts"], user=u["id"], dev=u["devices"][1]))
            events.append(dict(t=u["second_device_ts"] + 2, name="logged_in", user=u["id"], dev=u["devices"][1],
                               props={}))

    # Invited teammates join after the main loop, from their own stream (seed + 2): the main stream's
    # draws do not move, so every team creator and their history stay exactly as before.
    mrng = random.Random(seed + 2)
    add_members(mrng, users, teams, devices, pages, events, identifies)
    credit_walk(rng, users, teams, events, purchases, ledger, mrng)
    events = sorted((e for e in events if e["t"] < CUTOFF - 60), key=lambda e: (e["t"], e["user"], e["name"]))
    pages = sorted((p for p in pages if p["t"] < CUTOFF - 60), key=lambda p: (p["t"], p["dev"]["anon"]))
    purchases = [p for p in purchases if p["t"] < CUTOFF - 60]
    ledger = [x for x in ledger if x["t"] < CUTOFF - 60]
    return dict(users=users, teams=teams, devices=devices, pages=pages, events=events, identifies=identifies,
                purchases=purchases, ledger=ledger, rng=rng)


def gen_activity(rng, u, events, pages):
    """One user's events and logged-in page views, day by day."""
    last = (CUTOFF - 120 - DAY - u["signup"]) // DAY
    life = rng.expovariate(1 / (40 if u["persona"] == "ai" else 25))
    second = u["devices"][1] if len(u["devices"]) > 1 else None
    for d in range(last + 1):
        names = []
        if u["persona"] == "internal":
            if rng.random() < 0.55:
                names = ["message_sent"] * rng.randint(1, 4) + ["agent_run"] * rng.randint(0, 2) + ["doc_edited"]
        elif u["persona"] == "ai":
            pre = d < u["key_day"] if u["key_day"] is not None else False
            p = 0.32 * 0.8 ** (d / 7) if d <= life else 0.02
            if rng.random() < (p * 0.5 if pre else p):
                names = ["message_sent"] * rng.randint(1, 4) + ["doc_edited"] * rng.randint(0, 2)
                if not pre:
                    names += rng.choices(["agent_run", "skill_run"], [3, 1], k=rng.randint(1, 4))
                if rng.random() < 0.05:
                    names.append("teammate_invited")
            if u["key_day"] == d:
                names.append(rng.choices(["agent_run", "skill_run"], [8, 2])[0])
        elif u["persona"] == "chat":
            if rng.random() < (0.2 * 0.85 ** (d / 7) if d <= life else 0.015):
                names = ["message_sent"] * rng.randint(1, 3) + ["doc_edited"] * rng.randint(0, 2)
        elif d <= 9 and rng.random() < 0.08:
            names = ["logged_in"]
        if names and rng.random() < 0.4:
            names.append("logged_in")
        for name in names:
            t = draw_t(rng, u["signup"], d)
            dev = second if second and u["second_device_ts"] and t > u["second_device_ts"] and rng.random() < 0.3 \
                else u["devices"][0]
            props = {}
            if name in AI_COST:
                props = dict(run_id=rid(rng, "run"), cost=rng.choice(AI_COST[name]))
            events.append(dict(t=t, name=name, user=u["id"], dev=dev, props=props))
        if names:
            for _ in range(rng.randint(1, 2)):
                t = draw_t(rng, u["signup"], d)
                pages.append(dict(t=t, dev=u["devices"][0], path=rng.choice(["/app/chat", "/app/docs", "/app/agents"]),
                                  ref="", src=None, med=None, camp=None, user=u["id"], owner=u["id"]))


def add_members(mrng, users, teams, devices, pages, events, identifies):
    """Invited teammates, from their own stream so no creator's history moves.
    1. Most teammate_invited events from a team creator bring a new member into the same team.
    2. More teams are then given members until about a fifth of teams have more than one person
       (MULTI_MEMBER_TEAMS; an assumption, Hops' real team sizes are unknown). Each extra invite is placed
       on a moment when the creator was already active, so the creator's weekly activity and week-4
       retention cannot change. Team size does not depend on channel or anything else planted.
    A member joins 0 to 5 days after the invite: own device, a page view on the invite link (tagged
    utm_medium=invite, so channel invite), an identify, and simple activity. Members never pay: top-ups stay with the creator."""
    def join(owner, inv_t):
        t = draw_t(mrng, inv_t, mrng.randint(0, 5))
        if t > CUTOFF - 2 * DAY:
            return False
        dev = dict(anon=f"{mrng.getrandbits(128):032x}", ua=mrng.choice(UAS), ip=f"203.0.113.{mrng.randint(1, 254)}")
        devices.append(dev)
        first, last = mrng.choice(FIRST), mrng.choice(LAST)
        uid = rid(mrng, "usr")
        r = mrng.random()
        persona = "ai" if r < 0.5 else "chat" if r < 0.85 else "dormant"
        u = dict(id=uid, team=owner["team"], kind="member", signup=t, first=first, last=last, devices=[dev],
                 persona=persona, email=f"{first}.{last}.m{len(users)}@{owner['email'].split('@')[1]}".lower(),
                 channel="invite", last_touch=(None, None, None), second_device_ts=None,
                 key_day=min(int(mrng.expovariate(1 / 2.5)), 13) if persona == "ai" else None,
                 internal=False, role="member")
        users[uid] = u
        # Invite links carry utm_source=hops, utm_medium=invite, so the member's channel is "invite".
        pages.append(dict(t=t - mrng.randint(30, 240), dev=dev, path="/invite", ref="", src="hops", med="invite",
                          camp="team_invite", user=None, owner=uid))
        gen_activity(mrng, u, events, pages)
        identifies.append(dict(t=t + 1, user=uid, dev=dev))
        events.append(dict(t=t + mrng.randint(2, 5), name="signup_completed", user=uid, dev=dev, props={}))
        return True

    def eligible(owner):
        return not owner["internal"] and owner["role"] == "owner" and not teams[owner["team"]]["is_test"]

    with_members = set()
    invites = sorted((e for e in events if e["name"] == "teammate_invited"), key=lambda e: (e["t"], e["user"]))
    for inv in invites:
        owner = users[inv["user"]]
        if eligible(owner) and mrng.random() < P_INVITE_ACCEPTED and join(owner, inv["t"]):
            with_members.add(owner["team"])

    meaningful = {k for k, c in reference.event_catalog().items() if c["meaningful"]}
    active = defaultdict(list)  # creator -> their meaningful events early enough for a member to join
    for e in events:
        u = users[e["user"]]
        if e["name"] in meaningful and eligible(u) and u["team"] not in with_members and e["t"] < CUTOFF - 7 * DAY:
            active[u["id"]].append(e)
    creators = sorted(active)
    mrng.shuffle(creators)
    for uid in creators[:max(0, MULTI_MEMBER_TEAMS - len(with_members))]:
        owner = users[uid]
        for _ in range(mrng.choices([1, 2, 3, 4], [60, 25, 10, 5])[0]):
            at = mrng.choice(active[uid])
            t = at["t"] + mrng.randint(1, 59)
            # Same day and same day since signup as an event the creator already had, so nothing of theirs moves.
            if t // DAY != at["t"] // DAY or (t - owner["signup"]) // DAY != (at["t"] - owner["signup"]) // DAY:
                t = at["t"]
            events.append(dict(t=t, name="teammate_invited", user=uid, dev=at["dev"], props={}, member_stream=True))
            join(owner, t)


def credit_walk(rng, users, teams, events, purchases, ledger, mrng):
    """Per team: free grant, AI consumption, top-up when the balance runs out (payers only), refunds.
    The creator's runs are walked first with the main stream, exactly as before members existed. Members'
    runs are then fitted in with their own stream: a run goes ahead if the balance stays enough for every
    later creator run; otherwise a paying team tops up once more, and a non-paying team's run is blocked."""
    runs, member_runs = defaultdict(list), defaultdict(list)
    for e in events:
        if e["name"] in AI_COST:
            u = users[e["user"]]
            (runs if u["role"] == "owner" else member_runs)[u["team"]].append(e)
    dropped = set()

    def buy(team, u, t, packs=None):
        packs = packs or rng.choices([1, 2, 3, 5], [60, 20, 10, 10])[0]
        while abs(t - (u["signup"] + 30 * DAY)) < 45:  # keep the 30-day window unambiguous
            t -= 97
        t = max(t, team["created"] + 60)
        p = dict(id=rid(rng, "pur"), team=team["id"], user=u["id"], packs=packs, amount=packs * PACK_CENTS, t=t,
                 refunded_t=None, refunded_amount=0)
        purchases.append(p)
        ledger.append(dict(id=rid(rng, "led"), team=team["id"], user=u["id"], type="purchase",
                           credits=packs * PACK_CREDITS, t=t, source=p["id"]))
        events.append(dict(t=t + rng.randint(2, 8), name="credits_purchased", user=u["id"], dev=u["devices"][0],
                           props=dict(packs=packs, amount=p["amount"], currency="USD")))
        if rng.random() < 0.08:  # refunded first top-up: refunded in full within 14 days, often buys again
            rt = draw_t(rng, t, rng.randint(1, 13))
            p["refunded_t"], p["refunded_amount"] = rt, p["amount"]
            ledger.append(dict(id=rid(rng, "led"), team=team["id"], user=u["id"], type="refund",
                               credits=-packs * PACK_CREDITS, t=rt,
                               source=p["id"]))
            if rng.random() < 0.4:
                buy_again = rt + rng.randint(DAY, 4 * DAY)
                if buy_again < CUTOFF - 3600:
                    refund_free_buy(team, u, buy_again)
        return packs * PACK_CREDITS

    def refund_free_buy(team, u, t):  # second purchase, never refunded
        while abs(t - (u["signup"] + 30 * DAY)) < 45:
            t -= 97
        p = dict(id=rid(rng, "pur"), team=team["id"], user=u["id"], packs=1, amount=PACK_CENTS, t=t,
                 refunded_t=None, refunded_amount=0)
        purchases.append(p)
        ledger.append(dict(id=rid(rng, "led"), team=team["id"], user=u["id"], type="purchase",
                           credits=PACK_CREDITS, t=t, source=p["id"]))
        events.append(dict(t=t + 3, name="credits_purchased", user=u["id"], dev=u["devices"][0],
                           props=dict(packs=1, amount=PACK_CENTS, currency="USD")))

    for team in teams.values():
        u = users[team["owner"]]
        ledger.append(dict(id=rid(rng, "led"), team=team["id"], user=None, type="grant_free", credits=FREE_CREDITS,
                           t=team["created"], source="free"))
        bal, blocked = FREE_CREDITS, False
        if team["will_pay"] and u["persona"] != "ai" and u["persona"] != "internal":  # buys before any AI use
            t = draw_t(rng, team["created"], rng.randint(1, 20))
            if t < CUTOFF - 3600:
                bal += buy(team, u, t)
        for e in sorted(runs[team["id"]], key=lambda e: e["t"]):
            cost = e["props"]["cost"]
            if blocked:
                dropped.add(id(e))
                continue
            if bal < cost:
                if team["will_pay"]:
                    bal += buy(team, u, e["t"] - rng.randint(60, 600))
                else:
                    blocked = True
                    dropped.add(id(e))
                    continue
            bal -= cost
            ledger.append(dict(id=rid(rng, "led"), team=team["id"], user=u["id"], type="consumption", credits=-cost,
                               t=e["t"], source=e["props"]["run_id"]))
    for tid, mruns in member_runs.items():
        team, owner = teams[tid], users[teams[tid]["owner"]]
        for e in sorted(mruns, key=lambda e: e["t"]):
            cost = e["props"]["cost"]
            mine = sorted((x for x in ledger if x["team"] == tid), key=lambda x: x["t"])
            before = sum(x["credits"] for x in mine if x["t"] <= e["t"])
            low = min([before] + [before + sum(y["credits"] for y in mine if e["t"] < y["t"] <= x["t"])
                                  for x in mine if x["t"] > e["t"]])  # lowest balance from now on
            if low < cost:
                if not team["will_pay"]:
                    dropped.add(id(e))
                    continue
                extra_topup(mrng, team, owner, e["t"] - mrng.randint(60, 600), purchases, ledger, events)
            ledger.append(dict(id=rid(mrng, "led"), team=tid, user=e["user"], type="consumption", credits=-cost,
                               t=e["t"], source=e["props"]["run_id"]))
    events[:] = [e for e in events if id(e) not in dropped]
    for e in events:
        e["props"].pop("cost", None)


def extra_topup(mrng, team, owner, t, purchases, ledger, events):
    """A top-up a team needs only because its members used credits: bought by the creator, never refunded,
    drawn from the members' stream. Marked so its delivery noise also comes from the members' stream."""
    while abs(t - (owner["signup"] + 30 * DAY)) < 45:  # keep the 30-day window unambiguous
        t -= 97
    t = max(t, team["created"] + 60)
    p = dict(id=rid(mrng, "pur"), team=team["id"], user=owner["id"], packs=1, amount=PACK_CENTS, t=t,
             refunded_t=None, refunded_amount=0)
    purchases.append(p)
    ledger.append(dict(id=rid(mrng, "led"), team=team["id"], user=owner["id"], type="purchase", credits=PACK_CREDITS,
                       t=t, source=p["id"]))
    events.append(dict(t=t + mrng.randint(2, 8), name="credits_purchased", user=owner["id"], dev=owner["devices"][0],
                       props=dict(packs=1, amount=PACK_CENTS, currency="USD"), member_stream=True))


# ---------------------------------------------------------------- 2. the answer key (from the clean world)

def qualifying_purchase(p):
    """A top-up counts as 'paid' unless it was refunded in full within 14 days."""
    return not (p["refunded_t"] and p["refunded_amount"] >= p["amount"] and p["refunded_t"] - p["t"] <= 14 * DAY)


def usage_revenue(w):
    """Revenue per consumption entry: credits consumed x price paid, oldest credits first, free credits $0.
    A top-up refunded in full is worth $0 per credit. Returns {team: [(t, usd)]}."""
    paid = {p["id"]: (p["amount"] - p["refunded_amount"]) / 100 for p in w["purchases"]}
    out, lots = defaultdict(list), defaultdict(list)  # lots: [remaining credits, usd per credit]
    for x in sorted(w["ledger"], key=lambda x: (x["t"], x["type"] != "consumption")):
        if x["type"] == "grant_free":
            lots[x["team"]].append([x["credits"], 0.0])
        elif x["type"] == "purchase":
            lots[x["team"]].append([x["credits"], paid[x["source"]] / x["credits"]])
        elif x["type"] == "consumption":
            need, usd = -x["credits"], 0.0
            for lot in lots[x["team"]]:
                take = min(need, lot[0])
                lot[0] -= take
                need -= take
                usd += take * lot[1]
                if not need:
                    break
            out[x["team"]].append((x["t"], usd))
    return out


def answer_key(w):
    cat = reference.event_catalog()
    users, events = w["users"], w["events"]
    by_user = defaultdict(list)
    for e in events:
        by_user[e["user"]].append(e)
    pays = defaultdict(list)
    for p in w["purchases"]:
        pays[p["team"]].append(p)
    usage = usage_revenue(w)
    first_page = {}
    for p in w["pages"]:
        if p["owner"] and (p["owner"] not in first_page or p["t"] < first_page[p["owner"]]["t"]):
            first_page[p["owner"]] = p
    rows = []
    for u in sorted(users.values(), key=lambda u: u["id"]):
        evs = by_user[u["id"]]
        keys = [e["t"] for e in evs if cat[e["name"]]["key"]]
        key_ts = min(keys) if keys else None
        qual = sorted(p["t"] for p in pays[u["team"]] if qualifying_purchase(p))
        creator = u["role"] == "owner"  # paying is a team fact, credited once, to the team's creator
        paid_at = qual[0] if qual and creator else None
        key14 = key_ts is not None and key_ts - u["signup"] <= 14 * DAY
        paid30 = paid_at is not None and paid_at - u["signup"] <= 30 * DAY
        in_order = paid30 and key14 and paid_at >= key_ts
        eligible = u["signup"] + 29 * DAY <= CUTOFF
        retained = eligible and any(cat[e["name"]]["meaningful"] and 22 * DAY <= e["t"] - u["signup"] < 29 * DAY
                                    for e in evs)
        rev = sum(p["amount"] - p["refunded_amount"] for p in pays[u["team"]]
                  if creator and u["signup"] <= p["t"] < u["signup"] + 30 * DAY) / 100
        use = sum(v for t, v in usage[u["team"]] if creator and u["signup"] <= t < u["signup"] + 30 * DAY)
        fp = first_page.get(u["id"])
        rows.append(dict(
            user_id=u["id"], team_id=u["team"], signup_ts=u["signup"], signup_week=week_of(u["signup"]),
            is_internal=u["internal"], is_team_creator=creator, channel=reference.classify_touch(fp["src"], fp["med"], fp["ref"]) if fp else "",
            key_action_ts=key_ts or "", key_action_within_14d=key14, paid_at=paid_at or "",
            paid_within_30d=paid30, funnel_stage="paid_in_order" if in_order else
            "paid_out_of_order" if paid30 else "key_action" if key14 else "signed_up",
            retained_w4=retained, bookings_usd_30d=f"{rev:.2f}", usage_revenue_usd_30d=f"{use:.2f}"))
    # Funnel and channel table count team creators: an invited member is not a new signup (decision 0020).
    real = [r for r in rows if not r["is_internal"] and r["is_team_creator"]]  # team-creator signups
    invited = [r for r in rows if not r["is_internal"] and not r["is_team_creator"]]
    key = {"user_truth.csv": rows}
    def wk(i):
        return dt.datetime.fromtimestamp(START + i * 7 * DAY, dt.timezone.utc).date().isoformat()
    wau, broad, wau_ch = defaultdict(set), defaultdict(set), defaultdict(set)
    for e in events:
        u = users[e["user"]]
        if u["internal"]:
            continue
        c = cat[e["name"]]
        if not c["lifecycle"]:
            broad[week_of(e["t"])].add(u["id"])
        if c["meaningful"]:
            wau[week_of(e["t"])].add(u["id"])
            wau_ch[(week_of(e["t"]), u["channel"])].add(u["id"])
    key["wau.csv"] = [dict(week_start=wk(i), wau=len(wau[i]), broad_wau=len(broad[i])) for i in range(WEEKS)]
    key["wau_by_channel.csv"] = [dict(week_start=wk(i), channel=c, wau=len(wau_ch[(i, c)]))
                                 for i in range(WEEKS) for c in [*CHANNELS, "invite"]]
    fun = []
    for i in range(WEEKS):
        c = [r for r in real if r["signup_week"] == i]
        fun.append(dict(cohort_week_start=wk(i), team_creator_signups=len(c),
                        invited_signups=sum(r["signup_week"] == i for r in invited),
                        key_action_14d_users=sum(r["key_action_within_14d"] for r in c),
                        paid_in_order_30d_users=sum(r["funnel_stage"] == "paid_in_order" for r in c),
                        paid_out_of_order_30d_users=sum(r["funnel_stage"] == "paid_out_of_order" for r in c),
                        is_cohort_complete=START + (i + 1) * 7 * DAY + 30 * DAY <= CUTOFF))
    key["signup_funnel.csv"] = fun
    ret = []
    for i in range(WEEKS):
        for ch in CHANNELS:
            c = [r for r in real if r["signup_week"] == i and r["channel"] == ch]
            ret.append(dict(cohort_week_start=wk(i), channel=ch, team_creator_signups=len(c),
                            retained_w4_users=sum(r["retained_w4"] for r in c),
                            paid_30d_users=sum(r["paid_within_30d"] for r in c),
                            bookings_usd_30d=f"{sum(float(r['bookings_usd_30d']) for r in c):.2f}",
                            usage_revenue_usd_30d=f"{sum(float(r['usage_revenue_usd_30d']) for r in c):.2f}",
                            is_cohort_complete=START + (i + 1) * 7 * DAY + 30 * DAY <= CUTOFF, is_small_cell=len(c) < 20))
    key["retention_by_channel.csv"] = ret
    key["identity_map.csv"] = sorted(
        ({"anonymous_id": d["anon"], "user_id": u["id"]} for u in users.values() for d in u["devices"]),
        key=lambda r: r["anonymous_id"])
    return key


# ---------------------------------------------------------------- 3. the raw tables (clean world + noise)

def iso(ms):
    return (dt.datetime(1970, 1, 1) + dt.timedelta(milliseconds=ms)).isoformat(sep=" ", timespec="milliseconds")


def raw_tables(w, seed):
    """Wrap clean rows in RudderStack envelopes; plant duplicate delivery and the dropped credits_purchased."""
    # Noise has its own stream so it never changes the truth; invited members' rows use a second one
    # (seed + 3), so adding them does not move the noise on anyone else's rows.
    main = random.Random(seed + 1)
    users = w["users"]
    streams = {False: main, True: random.Random(seed + 3)}
    def id_stream(r):
        return iter(f"{r.getrandbits(128):032x}" for _ in range(10 ** 7))
    id_iters = {k: id_stream(r) for k, r in streams.items()}
    pick = dict(rng=main, ids=id_iters[False])

    def use(member):  # route the following draws to the member stream or the main one
        pick["rng"], pick["ids"] = streams[member], id_iters[member]

    def is_member(uid):
        return uid is not None and users[uid]["role"] == "member"

    def env(t, dev):
        rng = pick["rng"]
        j, lat = rng.randrange(1000), rng.randint(80, 2500)
        sent = t * 1000 + j + rng.randint(0, 20000)
        recv = sent + lat
        return dict(original_timestamp=iso(t * 1000 + j), sent_at=iso(sent), received_at=iso(recv),
                    timestamp=iso(recv - (sent - (t * 1000 + j))), anonymous_id=dev["anon"],
                    context_ip=dev["ip"], context_user_agent=dev["ua"], context_library_name="rudder-js")

    def deliver(rows, table, row, dup_p=0.015):
        rng = pick["rng"]
        rows[table].append(row)
        if rng.random() < dup_p:  # SDK retry: same id delivered again
            rows[table].append(dict(row, received_at=iso(rng.randint(2, 300) * 1000 + int(
                (dt.datetime.fromisoformat(row["received_at"]) - dt.datetime(1970, 1, 1)).total_seconds() * 1000))))

    out = defaultdict(list)
    gaps = defaultdict(lambda: dict(true_events=0, delivered_distinct=0, duplicate_rows=0))
    for e in w["events"]:
        use(is_member(e["user"]) or e.get("member_stream", False))
        g = gaps[e["name"]]
        g["true_events"] += 1
        if e["name"] == "credits_purchased" and pick["rng"].random() < 0.10:
            continue  # ad blocker / network: the ledger still has the purchase
        u = users[e["user"]]
        row = dict(id=next(pick["ids"]), user_id=u["id"], event=e["name"], event_text=e["name"], **env(e["t"], e["dev"]))
        if e["name"] == "signup_completed":
            row.update(zip(("context_campaign_source", "context_campaign_medium", "context_campaign_name"),
                           u["last_touch"]))
        row.update({k: v for k, v in e["props"].items()})
        deliver(out, "rudderstack.tracks", row)
        g["delivered_distinct"] += 1
    for p in w["pages"]:
        use(is_member(p["owner"]))
        uid = p["user"]
        row = dict(id=next(pick["ids"]), user_id=uid, path=p["path"], url=SITE + p["path"] + (
            f"?utm_source={p['src']}&utm_medium={p['med']}" if p["src"] else ""), referrer=p["ref"],
            context_campaign_source=p["src"], context_campaign_medium=p["med"], context_campaign_name=p["camp"],
            **env(p["t"], p["dev"]))
        p["id"] = row["id"]
        deliver(out, "rudderstack.pages", row)
    for i in w["identifies"]:
        use(is_member(i["user"]))
        u = users[i["user"]]
        deliver(out, "rudderstack.identifies",
                dict(id=next(pick["ids"]), user_id=u["id"], email=u["email"], first_name=u["first"], last_name=u["last"],
                     **env(i["t"], i["dev"])))
    for u in users.values():
        out["app.users"].append(dict(id=u["id"], email=u["email"], first_name=u["first"], last_name=u["last"],
                                     team_id=u["team"], role=u["role"], created_at=iso(u["signup"] * 1000)))
    bal = defaultdict(int)
    for x in w["ledger"]:
        bal[x["team"]] += x["credits"]
    for t in w["teams"].values():
        out["app.teams"].append(dict(id=t["id"], name=t["name"], created_at=iso(t["created"] * 1000),
                                     owner_user_id=t["owner"], is_test=t["is_test"], credit_balance=bal[t["id"]]))
    for p in w["purchases"]:
        out["billing.credit_purchases"].append(dict(
            id=p["id"], team_id=p["team"], user_id=p["user"], packs=p["packs"], credits=p["packs"] * PACK_CREDITS,
            amount_cents=p["amount"], currency="USD", status="succeeded", created_at=iso(p["t"] * 1000),
            refunded_at=iso(p["refunded_t"] * 1000) if p["refunded_t"] else None, amount_refunded=p["refunded_amount"]))
    for x in sorted(w["ledger"], key=lambda x: (x["t"], x["id"])):
        out["billing.credit_ledger"].append(dict(id=x["id"], team_id=x["team"], user_id=x["user"],
                                                 entry_type=x["type"], credits=x["credits"],
                                                 occurred_at=iso(x["t"] * 1000), source_id=x["source"]))
    dup = defaultdict(int)
    seen = set()
    for r in out["rudderstack.tracks"]:
        if r["id"] in seen:
            dup[r["event"]] += 1
        seen.add(r["id"])
    for name, g in gaps.items():
        g["duplicate_rows"] = dup[name]
    return out, gaps


def build(seed=42):
    w = simulate(seed)
    key = answer_key(w)
    raw, gaps = raw_tables(w, seed)
    key["event_gaps.csv"] = [dict(event=k, **v) for k, v in sorted(gaps.items())]
    owners = {}
    for p in w["pages"]:  # true owner of every anonymous (pre-identify) page view
        if p["owner"] and p["user"] is None:
            owners[p["id"]] = (p["dev"]["anon"], p["owner"])
    key["anonymous_page_owner.csv"] = [dict(page_id=k, anonymous_id=a, true_user_id=u) for k, (a, u) in
                                       sorted(owners.items())]
    meta = dict(seed=seed, start=iso(START * 1000), cutoff=iso(CUTOFF * 1000),
                users=len(w["users"]), purchases=len(w["purchases"]), blocked_note="see README")
    return raw, key, meta


# ---------------------------------------------------------------- 4. writers

def write_duckdb(raw, path):
    import duckdb
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.unlink(missing_ok=True)
    con = duckdb.connect(str(path))
    for schema in ("rudderstack", "app", "billing"):
        con.execute(f"create schema {schema}")
    for table, rows in raw.items():
        cols = list(dict.fromkeys(k for r in rows for k in r))
        ts = {c for c in cols if c.endswith(("_at", "timestamp")) and c != "user_agent"}
        types = {c: "TIMESTAMP" if c in ts else "BIGINT" if c in ("packs", "credits", "amount_cents",
                 "amount_refunded", "credit_balance") else "BOOLEAN" if c == "is_test" else "VARCHAR" for c in cols}
        con.execute(f"create table {table} ({', '.join(f'{c} {types[c]}' for c in cols)})")
        with tempfile.TemporaryDirectory() as tmp:  # bulk load: far faster than row-by-row inserts
            f = Path(tmp) / "t.csv"
            with open(f, "w", newline="") as fh:
                wr = csv.writer(fh)
                wr.writerows([r.get(c) for c in cols] for r in rows)
            con.execute(f"copy {table} from '{f}' (header false)")
    con.close()


def write_key(key, meta, out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    for name, rows in key.items():
        with open(out / name, "w", newline="") as f:
            wr = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
            wr.writeheader()
            wr.writerows(rows)
    (out / "meta.json").write_text(json.dumps(meta, indent=2) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--db", default=str(ROOT / "data" / "raw.duckdb"))
    ap.add_argument("--expected", default=str(ROOT / "expected"))
    a = ap.parse_args()
    raw, key, meta = build(a.seed)
    write_duckdb(raw, a.db)
    write_key(key, meta, a.expected)
    print(f"wrote {a.db} and {a.expected}/ ({meta['users']} users, {meta['purchases']} top-ups)")


if __name__ == "__main__":
    main()
