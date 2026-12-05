"""Limit-entry plans (screener/limits.py) from the scan to the paper broker and the forward-test brief. No network."""
import json

import numpy as np
import pandas as pd
import pytest
from fastapi.testclient import TestClient

import edgewise.api.app as api
from edgewise.backtest import grade
from edgewise.forwardtest import brief, broker, setups
from edgewise.research.structure_map import open_gaps
from edgewise.screener import limits, scan, today
from edgewise.ta import zones

T = 60 * 16_666_667
COIN = "BINANCE:AAAUSDT.P"
FLAGS = {"trend": True, "structure": False, "volume": True}
EXTRA = {"value_traded": 5e8, "market": "crypto", "pump": False}


def frame(seed=1, n=300, drift=0.0):
    rng = np.random.default_rng(seed)
    close = np.round(100 * np.exp(np.cumsum(rng.normal(drift, 0.01, n))), 2)
    open_ = np.r_[close[0], close[:-1]]
    wick = np.abs(rng.normal(0, 0.4, (2, n)))
    return pd.DataFrame({"open": open_, "high": np.round(np.maximum(open_, close) + wick[0], 2),
                         "low": np.round(np.minimum(open_, close) - wick[1], 2), "close": close,
                         "volume": rng.uniform(1e6, 2e6, n)},
                        index=pd.date_range("2026-01-01", periods=n, freq="1h", tz="UTC"))


def level(monkeypatch, *near_far, kind="order block"):
    monkeypatch.setattr(limits, "levels", lambda df, side: [{"kind": kind, "near": n, "far": f} for n, f in near_far])


# ── levels ───────────────────────────────────────────────────
def test_levels_wait_on_the_right_side_nearest_first():
    seen = 0
    for seed in range(25):
        df = frame(seed)
        close, atr = df["close"].iloc[-1], limits.ind.atr(df, 14).iloc[-1]
        for side, sgn in (("long", 1), ("short", -1)):
            found = limits.levels(df, side)
            gaps = [sgn * (close - z["near"]) for z in found]
            assert gaps == sorted(gaps) and all(g >= limits.MIN_PULL * atr for g in gaps)
            assert all(sgn * (z["near"] - z["far"]) > 0 for z in found)  # the price reaches `near` first
            seen += len(found)
    assert seen > 25


def test_a_gap_is_cut_to_the_part_no_later_bar_traded_into():
    high, low = np.array([10.0, 12, 15, 15, 14]), np.array([9.0, 10, 13, 12, 11])
    assert open_gaps(high, low, 1.0) == [(2, 10.0, 11.0)]
    assert open_gaps(high, np.array([9.0, 10, 13, 12, 9.5]), 1.0) == []  # filled


def test_the_order_block_is_gone_once_a_close_breaks_it():
    for seed in range(60):
        df = frame(seed)
        if block := zones.ob_now(df, True):
            broke = pd.concat([df, pd.DataFrame(
                {"open": block[0], "high": block[0], "low": block[0] * 0.97, "close": block[0] * 0.98, "volume": 1e6},
                index=[df.index[-1] + pd.Timedelta(hours=1)])])
            assert zones.ob_now(broke, True) is None
            return
    raise AssertionError("no seed left an order block")


# ── plans ────────────────────────────────────────────────────
def test_a_setups_limit_keeps_its_stop_and_target(monkeypatch):
    df = frame()
    c, atr = float(df["close"].iloc[-1]), float(limits.ind.atr(df, 14).iloc[-1])
    plan = {"entry": c, "stop": c - 3 * atr, "targets": [c + 6 * atr],
            "tps": [{"r": 1.0, "pct": 50, "price": c + 3 * atr}]}
    level(monkeypatch, (c - atr, c - 2 * atr))
    p = limits.beside(COIN, df, "long", plan, T, "Mine")
    assert c > p["entry"] > p["stop"] == plan["stop"] and p["targets"] == plan["targets"]
    assert p["rr"] == pytest.approx(3.5, abs=0.05)           # 2R at market
    assert p["tps"][0]["price"] == plan["tps"][0]["price"] and p["tps"][0]["r"] == pytest.approx(2.0, abs=0.05)
    assert all(p[k] for k in ("thesis", "invalidation", "against")) and p["size_pct"] > 0
    assert "failed testing" in limits.beside(COIN, df, "long", plan, T, "Mine", watch_only=True)["against"]
    near = (c - 2.8 * atr, c - 4 * atr)                      # inside the noise of the stop, though fees would allow it
    assert limits._plan(COIN, "long", {"kind": "x", "near": near[0], "far": near[1]}, near[0], plan["stop"], c, T)
    level(monkeypatch, near)
    assert limits.beside(COIN, df, "long", plan, T, "Mine") is None
    level(monkeypatch)
    assert limits.beside(COIN, df, "long", plan, T, "Mine") is None


@pytest.mark.parametrize("side", ["long", "short"])
@pytest.mark.parametrize("kind,r", [("intraday", 2.0), ("swing", 3.0)])
def test_any_coin_gets_a_plan_at_the_crypto_reward_minimum(monkeypatch, side, kind, r):
    df, sgn = frame(), 1 if side == "long" else -1
    c, atr = float(df["close"].iloc[-1]), float(limits.ind.atr(df, 14).iloc[-1])
    level(monkeypatch, (c - sgn * atr, c - sgn * 1.2 * atr))
    p = limits.for_coin(COIN, df, side, kind, T, FLAGS, EXTRA)
    assert sgn * (c - p["entry"]) > 0 and sgn * (p["entry"] - p["stop"]) >= limits.MIN_STOP * atr - 1e-9
    assert p["rr"] >= r and p["rr"] == pytest.approx(r, abs=0.05)
    assert p["grade"] in "DF" and p["met"] == 2 and "No backtest covers limit entries" in p["against"]
    for x in (p["entry"], p["stop"], *p["targets"]):
        assert round(x, 2) == x                              # on the coin's own decimals
    level(monkeypatch, (c - sgn * 4 * atr, c - sgn * 5 * atr))  # out of reach
    assert limits.for_coin(COIN, df, side, kind, T, FLAGS, EXTRA) is None


def test_no_plan_when_fees_would_eat_it_or_the_stop_is_absurdly_far():
    z = {"kind": "support", "near": 100.0, "far": 99.0}
    assert limits._plan(COIN, "long", z, 100.0, 99.0, 102.0, T)["cost_r"] == pytest.approx(0.1)
    assert limits._plan(COIN, "long", z, 100.0, 99.9, 100.2, T) is None   # fees are the whole risk
    assert limits._plan(COIN, "long", z, 100.0, 45.0, 210.0, T) is None   # over MAX_AWAY
    assert limits._plan(COIN, "short", z, 100.0, 140.0, -20.0, T) is None  # a short cannot make more than 100%


def test_prices_round_on_the_coins_decimals_without_float_noise():
    df = pd.DataFrame({k: [0.0000123, 0.0000125] for k in ("open", "high", "low", "close")})
    assert limits._decimals(df) == 7
    assert limits._fit(0.1 + 0.2, 1, True) == 0.3 and limits._fit(1.23, 1, True) == 1.3 and limits._fit(1.23, 1, False) == 1.2


def test_every_coin_is_planned_and_counted_with_no_live_strategy(monkeypatch):
    uni = [{"symbol": f"BINANCE:{n}USDT.P", "name": n, "value": 5e8, "venues": ["binance"]} for n in ("BTC", "AAA", "NEW")]
    asked = []

    def fake(m, k, v, tfs, *a):
        asked.extend(tfs)
        return uni, {(u["symbol"], tf): frame(i, 20 if u["name"] == "NEW" else 300) for i, u in enumerate(uni) for tf in tfs}, "x"

    monkeypatch.setattr(scan, "strategies", lambda *a, **k: [])
    monkeypatch.setattr(scan, "_universe", fake)
    monkeypatch.setattr(scan, "_pump_flags", lambda *a: {})
    out = scan.scan("crypto", "intraday")
    assert asked == ["1h"] and out["rows"] == [] and [c["name"] for c in out["coins"]] == ["BTC", "AAA"]
    assert "from 2 of 3 coins" in out["coins_note"] and "1 could not be planned" in out["coins_note"]
    end = frame().index[-1].timestamp() + 3_600
    assert {c[s]["expires"] for c in out["coins"] for s in ("long", "short") if c[s]} <= {end + 10 * 3_600}


# ── paper broker ─────────────────────────────────────────────
@pytest.fixture
def world(monkeypatch, tmp_path):
    rows: list[tuple[float, ...]] = [(T - 60, 100.0, 100.5, 99.5, 100.0)]
    monkeypatch.setattr(today, "DIR", tmp_path / "today")
    monkeypatch.setattr(scan, "JOBS", tmp_path / "jobs")
    monkeypatch.setattr(broker, "bars", lambda s, since, now: ([r for r in rows if since <= r[0] <= now], 60))
    monkeypatch.setattr(broker, "last_price", lambda s, now: 100.0)
    monkeypatch.setattr(broker.levmod, "brackets", lambda: None)
    return rows, tmp_path / "paper.json"


def lim(side="long", **kw):
    d = 1 if side == "long" else -1
    return {"entry": 100.0 - 2 * d, "stop": 100.0 - 4 * d, "targets": [100.0 + 2 * d], "level": "order block",
            "zone": [97.0, 98.0], "rr": 2.0, "expires": T + 600, "size_pct": 49.0, "cost_r": 0.05, "thesis": "It holds.",
            "invalidation": "The stop.", "against": "Untested.", "grade": "F", "risk": "high", "score": 20.0, "why": [],
            "met": 2, "total": 6, "flags": {}, **kw}


def placed(path, side="long", **kw):
    row = limits.row_for({"symbol": COIN, side: lim(side, **kw)}, side, "intraday")
    su = setups.record(row, T - 60, "intraday", "recorded", "limit")
    return broker.place_setups([{"symbol": COIN, "side": side, "setup": su}], T, path)[0]


def after(path, now):
    state = broker.load(path)
    broker.sync(state, now)
    broker.save(state, path)
    return state


@pytest.mark.parametrize("side", ["long", "short"])
def test_a_limit_plan_waits_then_fills_at_its_price(world, side):
    rows, path = world
    assert placed(path, side)["ok"]
    order = broker.load(path)["orders"][0]
    assert (order["type"], order["price"], order["expires"]) == ("limit", lim(side)["entry"], T + 600)
    rows.append((T, 100.0, 101.0, 99.0, 100.0))
    assert after(path, T + 90)["orders"]
    rows.append((T + 60, 100.0, 102.5, 97.5, 100.0))  # touches the limit and the target: a fill, never a missed order
    state = after(path, T + 150)
    assert not state["orders"] and not state["unfilled"]
    p = state["positions"][0]
    assert p["entry"] == lim(side)["entry"] and p["setup"]["order"] == "limit" and p["setup"]["spec"] == "limit:intraday"


def test_the_target_first_ends_it_but_only_on_a_closed_bar(world):
    rows, path = world
    placed(path)
    rows.append((T, 100.0, 102.5, 99.0, 102.0))
    assert after(path, T + 30)["orders"]  # still forming: the limit could fill in the rest of it
    state = after(path, T + 60)
    assert not state["orders"] and [(u["reason"], u["ended"]) for u in state["unfilled"]] == [("target", T + 60)]


def test_it_runs_out_only_once_the_bars_to_its_end_are_read(world):
    rows, path = world
    placed(path)
    rows.extend((T + 60 * i, 100.0, 101.0, 99.0, 100.0) for i in range(5))
    assert after(path, T + 900)["orders"]  # the provider is behind: a fill could still be in the missing bars
    rows.extend((T + 60 * i, 100.0, 101.0, 99.0, 100.0) for i in range(5, 10))
    rows.append((T + 600, 100.0, 101.0, 97.0, 100.0))  # touches the limit, after its end
    state = after(path, T + 900)
    assert not state["positions"] and [(u["reason"], u["ended"]) for u in state["unfilled"]] == [("expired", T + 600)]


def test_a_cancelled_limit_is_kept_and_a_plan_that_ran_out_is_refused(world, monkeypatch):
    _, path = world
    placed(path)
    monkeypatch.setattr(broker.time, "time", lambda: T + 30)
    broker.cancel(broker.load(path)["orders"][0]["id"], path)
    assert [u["reason"] for u in broker.load(path)["unfilled"]] == ["cancelled"]
    out = placed(path, expires=T - 1)
    assert not out["ok"] and "run out" in out["error"] and not broker.load(path)["orders"]


def test_a_hand_placed_limit_never_runs_out(world):
    rows, path = world
    assert broker.place(COIN, "long", "limit", 96.0, 102.0, 98.0, T, path)["ok"]
    rows.append((T, 100.0, 103.0, 99.0, 102.0))  # past its target, unfilled
    state = after(path, T + 86_400)
    assert len(state["orders"]) == 1 and "expires" not in state["orders"][0] and not state["unfilled"]


# ── from the popup ───────────────────────────────────────────
def test_the_plan_comes_from_the_saved_scan_and_a_missing_one_is_refused(world, monkeypatch):
    job = {"job_id": "a" * 12, "kind": "intraday", "started": T - 60, "updated": T - 60, "status": "done", "result": {
        "rows": [{"symbol": COIN, "spec": "strategies/x.yaml", "side": "long", "strategy": "X", "tf": "1h",
                  "plan": {"entry": 100.0, "stop": 96.0, "targets": [108.0], "limit": None}}],
        "coins": [{"symbol": COIN, "long": lim(), "short": None}]}}
    monkeypatch.setattr(scan, "get", lambda j: job if j == "a" * 12 else None)
    key = {"symbol": COIN, "side": "long"}
    asks = [key | {"spec": "limit:intraday", "order": "limit"},
            key | {"spec": "limit:intraday", "order": "market"},                 # a coin plan is only ever a limit
            key | {"spec": "limit:intraday", "order": "limit", "side": "short"},  # no short plan
            key | {"spec": "limit:swing", "order": "limit"},                     # another scan's kind
            key | {"spec": "strategies/x.yaml", "order": "limit"},               # the setup has no limit plan
            key | {"spec": "strategies/x.yaml"}]                                 # its market plan still works
    got = setups.rows_for(asks, "a" * 12, T)
    assert [g is not None for g in got] == [True, False, False, False, False, True]
    su = got[0]["setup"]
    assert (su["order"], su["plan"]["entry"], su["expires"], su["rr"]) == ("limit", 98.0, T + 600, 2.0)
    assert "order" not in got[5]["setup"] and got[5]["setup"]["plan"]["entry"] == 100.0
    assert setups.rows_for(asks[:1], None, T) == [None]  # coin plans are never read from the logs


def test_the_route_passes_the_order_type_and_rejects_others(monkeypatch):
    seen = []
    monkeypatch.setattr(api.paper_setups, "rows_for", lambda keys, job, now: seen.extend(keys) or [None for _ in keys])
    monkeypatch.setattr(api.paper_broker, "place_setups", lambda rows: [])
    client, item = TestClient(api.app), {"symbol": COIN, "spec": "limit:swing", "side": "long"}
    assert client.post("/api/paper/setups", json={"items": [item | {"order": "limit"}, item]}).status_code == 200
    assert [k["order"] for k in seen] == ["limit", "market"]
    assert client.post("/api/paper/setups", json={"items": [item | {"order": "stop"}]}).status_code == 422


# ── the brief ────────────────────────────────────────────────
def test_limit_trades_are_judged_apart_and_unfilled_orders_count(monkeypatch):
    monkeypatch.setattr(grade, "strategy_grades", list)
    monkeypatch.setattr(brief, "backtest_of", lambda *a: {"expectancy_r": 0.5, "symbol": "x", "trades": 99})
    monkeypatch.setattr(brief, "strategy_file", lambda s: {"exists": True, "status": None, "status_note": None,
                                                           "summary": None, "bars": None})
    plan = {"entry": 98.0, "stop": 96.0, "targets": [102.0]}

    def su(**kw):
        return {"how": "recorded", "spec": "strategies/none.yaml", "strategy": "Mine", "tf": "1h", "strategy_grade": "B", "plan": plan, **kw}

    def t(i, type_, r, **kw):
        return {"id": str(i), "market": "crypto", "type": type_, "opened": T + i * 86_400, "r": r, "pnl": r, "setup": su(**kw)}

    closed = [t(i, "limit", -1.0, order="limit") for i in range(10)] + [t(20, "market", 2.0)]
    ended = [{"market": "crypto", "type": "limit", "created": T, "reason": w, "setup": su(order="limit")}
             for w in ("expired", "target", "target", "cancelled")]
    got = {s["order"]: s for s in brief._strategies(closed, [], {}, {}, T + 40 * 86_400, ended)}
    assert got["market"]["fills"] is None and got["market"]["backtest"] and got["market"]["net_r"] == 2.0
    one = got["limit"]
    assert one["backtest"] is None and one["verdict"] == "losing" and one["request"] is None  # Improve is for market entries
    assert one["fills"] == {"filled": 10, "expired": 1, "target": 2, "cancelled": 1, "dropped": 0,
                            "fill_pct": pytest.approx(100 * 10 / 13), "per_order_r": pytest.approx(-10 / 13)}
    assert any("limit entries" in a for a in brief._attention([], list(got.values())))


def test_a_day_with_only_unfilled_orders_still_gets_a_brief(world, monkeypatch):
    rows, path = world
    placed(path)
    rows.extend((T + 60 * i, 100.0, 101.0, 99.0, 100.0) for i in range(11))
    after(path, T + 900)
    monkeypatch.setattr(grade, "strategy_grades", list)
    key = brief.key_for("day", T)
    start, end = brief.window("day", key)
    assert brief._active(broker.load(path), start, end) and not brief._active(broker.load(path), end, end + 86_400)
    out = json.loads(json.dumps(brief.build("day", key, T + 900, path)))
    assert [(u["strategy"], u["reason"], u["level"]) for u in out["unfilled"]] == [("Level limits, intraday", "expired", "order block")]
    s = out["strategies"][0]
    assert (s["order"], s["levels_only"], s["closed"], s["verdict"], s["fills"]["fill_pct"]) == ("limit", True, 0, "waiting", 0)


def test_the_brief_says_no_strategy_backs_a_coin_plan():
    su = setups.record(limits.row_for({"symbol": COIN, "long": lim()}, "long", "swing"), T, "swing", "recorded", "limit")
    assert su["conditions"] is None
    assert brief.why(su).startswith("It holds. No strategy backs it: 2 of 6 chart checks agreed.")
    v = {"setup": su, "best_r": 0.5, "reason": "stop", "r": -1.0, "rr": 2.0, "after_r": None, "btc_pct": None,
         "late_r": 0.0, "cost_r": 0.05, "crowd": 0}
    wrong = " ".join(brief.review(v)["wrong"])
    assert "no strategy backs it (2 of 6 chart checks agreed)" in wrong and "had not fired" not in wrong
