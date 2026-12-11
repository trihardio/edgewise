"""IDX brief: no look-ahead, IDX fill rules, the cost formula, split adjustment, levels and the route."""

import json
import math

import numpy as np
import pandas as pd
import pytest
import yaml
from fastapi.testclient import TestClient

import edgewise.api.app as api
from edgewise.brief import backtest, build, data, drawings, picks, signals
from edgewise.data.market import ROOT
from edgewise.ta.cost_distribution import position_cost

IDX = yaml.safe_load((ROOT / "config" / "markets.yaml").read_text(encoding="utf-8"))["idx"]
N, CODES = 330, [f"S{i:02d}" for i in range(12)]
DAYS = pd.bdate_range("2025-01-01", periods=N)
SPLIT_DAY, SPLIT_CODE = 300, "S03"  # a 1:2 split late in the series


def _official(upto: int) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Synthetic exchange summaries for the first `upto` sessions: random walks, real fields, one split."""
    rng = np.random.default_rng(7)
    ret = rng.normal(0.0005, 0.025, (N, len(CODES)))
    close = np.round(1000 * np.exp(np.cumsum(ret, axis=0)) / 5) * 5
    spread = np.abs(rng.normal(0, 0.012, (N, len(CODES))))
    open_ = np.round(close * (1 + rng.normal(0, 0.008, (N, len(CODES)))) / 5) * 5
    high, low = np.maximum(open_, close) * (1 + spread), np.minimum(open_, close) * (1 - spread)
    volume = rng.integers(40_000_000, 160_000_000, (N, len(CODES))).astype(float)
    fbuy, fsell = volume * rng.uniform(0.1, 0.4, volume.shape), volume * rng.uniform(0.1, 0.4, volume.shape)
    listed = np.full_like(volume, 5e9)
    j = CODES.index(SPLIT_CODE)
    for arr in (close, open_, high, low):  # after the split the raw price halves ...
        arr[SPLIT_DAY:, j] /= 2
    for arr in (volume, fbuy, fsell, listed):  # ... and share counts double
        arr[SPLIT_DAY:, j] *= 2
    prev = np.vstack([close[:1], close[:-1]])
    prev[SPLIT_DAY, j] = close[SPLIT_DAY - 1, j] / 2  # the exchange's adjusted reference price
    rows = [{"date": DAYS[i], "code": c, "name": f"Stock {c}", "prev": prev[i, k], "open": open_[i, k],
             "high": high[i, k], "low": low[i, k], "close": close[i, k], "volume": volume[i, k],
             "value": volume[i, k] * close[i, k], "freq": 5000.0, "fbuy": fbuy[i, k], "fsell": fsell[i, k],
             "nr_value": 0.0, "listed": listed[i, k]} for i in range(upto) for k, c in enumerate(CODES)]
    ix = 7000 * np.exp(np.cumsum(rng.normal(0, 0.008, N)))
    index = pd.DataFrame({"date": DAYS[:upto], "prev": np.r_[ix[0], ix[:-1]][:upto], "high": (ix * 1.006)[:upto],
                          "low": (ix * 0.994)[:upto], "close": ix[:upto], "value": 1e13, "freq": 1e6})
    return pd.DataFrame(rows), index


def _outside(upto: int) -> pd.DataFrame:
    rng = np.random.default_rng(11)
    parts = []
    for s in data.OUTSIDE:
        c = 100 * np.exp(np.cumsum(rng.normal(0, 0.01, N)))
        d = pd.DataFrame({"open": c, "high": c * 1.01, "low": c * 0.99, "close": c, "volume": 1.0}, index=DAYS)[:upto]
        d["symbol"] = s
        parts.append(d.set_index("symbol", append=True))
    out = pd.concat(parts)
    out.index.names = ["date", "symbol"]
    return out


def _ctx(tmp_path, monkeypatch, upto: int) -> build.Context:
    cache = tmp_path / f"cache{upto}"
    cache.mkdir()
    stocks, index = _official(upto)
    stocks.to_parquet(cache / "idx_official.parquet")
    index.to_parquet(cache / "idx_index.parquet")
    _outside(upto).to_parquet(cache / "outside_daily.parquet")
    monkeypatch.setattr(data, "CACHE", cache)
    return build.Context.load()


def _same(a, b, path=""):
    if isinstance(a, dict):
        assert set(a) == set(b), path
        for k in a:
            _same(a[k], b[k], f"{path}.{k}")
    elif isinstance(a, list):
        assert len(a) == len(b), path
        for k, (x, y) in enumerate(zip(a, b, strict=True)):
            _same(x, y, f"{path}[{k}]")
    elif isinstance(a, float) and isinstance(b, (int, float)):
        assert math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-9), f"{path}: {a} != {b}"
    else:
        assert a == b, f"{path}: {a!r} != {b!r}"


SPEC = """
name: Test Uptrend
summary: Close above its 20-session average.
status: backtesting
market: idx
symbols: [IDX:S00]
timeframe: 1d
indicators: {ma: "sma(close, 20)"}
long: {rules: ["close > ma"], confluences: {min_score: 0, items: []}}
short: null
exit: {stop: {type: atr, length: 14, mult: 2.0}, target: {type: percent, value: 30}, time_stop_bars: 40}
risk: {initial_equity: 100000000, risk_per_trade_pct: 1.0, max_position_pct: 20}
costs: market
"""


def _graded(tmp_path, monkeypatch, grade="C"):
    """Make the picks read one test strategy at `grade` instead of the repo's real grades."""
    spec = tmp_path / "test-uptrend.yaml"
    spec.write_text(SPEC, encoding="utf-8")
    row = {"spec": str(spec), "name": "Test Uptrend", "tf": "1d", "kind": "swing", "grade": grade, "score": 50.0,
           "eligible": picks.grade_ok(grade, "C"), "tested_on": "LQ45 · 45 stocks", "oos_trades": 120,
           "oos_expectancy_r": 0.2, "oos_profit_factor": 1.4, "why": "one gate fails"}
    monkeypatch.setattr(picks, "strategies", lambda floor, grades=None: [row])


def test_brief_for_a_day_does_not_change_when_later_data_exists(tmp_path, monkeypatch):
    _graded(tmp_path, monkeypatch)
    k = 280  # before the split on day 300, so the full history rescales this day's bars and the cut one does not
    cut = build.build(_ctx(tmp_path, monkeypatch, k + 1), DAYS[k])
    full = build.build(_ctx(tmp_path, monkeypatch, N), DAYS[k])
    for b in (cut, full):
        for key in ("built_at", "night_known", "scorecard", "headlines", "live"):  # these depend on when it was built
            b.pop(key)
    assert cut["picks"]["swing"] and cut["stocks"], "the synthetic day should produce candidates"
    _same(cut, full)


def test_picks_need_a_graded_strategy_and_carry_a_spread_out_ladder(tmp_path, monkeypatch):
    ctx = _ctx(tmp_path, monkeypatch, N)
    _graded(tmp_path, monkeypatch, "D")  # below the floor: no picks at all, and the brief says why
    b = build.build(ctx, DAYS[-1])
    assert b["picks"] == {"intraday": [], "swing": [], "bagger": []} and "No picks" in b["pick_rules"]["note"]
    assert b["status"]["validated"] is False and b["status"]["paper_only"] is True
    _graded(tmp_path, monkeypatch, "C")
    b = build.build(ctx, DAYS[-1])
    sw = b["picks"]["swing"]
    assert 0 < len(sw) <= ctx.cfg["picks"]["swing"]["show_max"] and b["picks"]["intraday"] == []
    for p in sw:
        pl, tps = p["plan"], p["plan"]["targets"]
        assert p["strategy"]["grade"] == "C" and pl["stop"] < pl["entry"] < tps[0]["price"]
        assert [t["label"] for t in tps] == ["TP1", "TP2", "TP3"] and tps[-1]["full_exit"]  # +30% -> three levels
        gains = [t["gain_pct"] for t in tps]
        assert all(b_ - a_ >= 8 for a_, b_ in zip([0, *gains], gains, strict=False)), gains  # about 10% apart, not 3 then 5
        assert tps[-1]["price"] <= pl["target"] and pl["stop_dist"] % pl["tick"] == 0
        assert all(t["price"] % signals.tick(t["price"], IDX["tick_size_bands"]) == 0 for t in tps)
        if p["lots"]:
            assert sum(t["lots"] for t in tps) == p["lots"]
        out = build.resolve(ctx, len(DAYS) - 30, p["ticker"], pl)  # the ladder resolves as one weighted trade
        assert out is None or "filled" in out
    assert b["foreign"] and b["foreign"]["net"] == pytest.approx(b["foreign"]["buy"] - b["foreign"]["sell"])


def test_the_bars_a_strategy_sees_name_their_stock_and_a_failing_rule_is_reported(tmp_path, monkeypatch):
    ctx = _ctx(tmp_path, monkeypatch, N)
    t = ctx.p["close"].columns[0]
    # foreign_net() finds the stock by this tag; without it the rule read NaN and the strategy never gave a pick
    assert picks._frame(ctx, len(ctx.dates) - 1, t, "1d").attrs["symbol"] == f"IDX:{t}"
    _graded(tmp_path, monkeypatch, "C")
    from edgewise.screener import hunt
    from edgewise.strategies.expr import ExprError

    def broken(*a, **k):
        raise ExprError("breadth() failed in 'breadth(50) > 0.5': boom")

    monkeypatch.setattr(hunt, "strategy_signal", broken)
    note = build.build(ctx, DAYS[-1])["pick_rules"]["note"]
    assert "could not run" in note and "breadth() failed" in note  # an error is never shown as a quiet day


def test_a_quiet_day_names_the_rule_that_stopped_each_strategy(tmp_path, monkeypatch):
    ctx = _ctx(tmp_path, monkeypatch, N)
    _graded(tmp_path, monkeypatch, "C")
    from edgewise.screener import hunt

    def quiet(spec, df, side, look, state=None):
        state["rules"] = [("close > ma50", True), ("breadth(50) > 0.4", False)]

    monkeypatch.setattr(hunt, "strategy_signal", quiet)
    rules = build.build(ctx, DAYS[-1])["pick_rules"]
    live = [s for s in rules["strategies"] if s["eligible"]]
    assert live and all(s["today"]["fired"] == 0 and s["today"]["pass"] == 0 and s["today"]["scanned"] > 0
                        and s["today"]["rule"] == "breadth(50) > 0.4" for s in live)
    assert rules["note"].startswith("No picks") and "market breadth" in rules["note"] and "40%" in rules["note"]


def test_hourly_bars_are_fetched_once_per_stock_not_once_per_intraday_strategy(tmp_path, monkeypatch):
    # 2026-12-05: 8 intraday strategies x 57 stocks made 456 Yahoo downloads of 57 stocks' bars (~45 s of a 134 s brief)
    ctx = _ctx(tmp_path, monkeypatch, N)
    _graded(tmp_path, monkeypatch, "C")
    row = picks.strategies("C")[0]
    rows = [{**row, "name": n, "tf": "1h", "kind": "intraday"} for n in ("A", "B", "C")]
    monkeypatch.setattr(picks, "strategies", lambda floor, grades=None: rows)
    from edgewise.data import market
    from edgewise.screener import hunt

    calls: list[str] = []
    hours = pd.date_range(end=DAYS[-1], periods=picks.MIN_BARS + 10, freq="h", tz="UTC")

    def fetch(symbol, tf, *a, **k):
        calls.append(symbol)
        return pd.DataFrame({"open": 1000.0, "high": 1010.0, "low": 990.0, "close": 1000.0, "volume": 1e6}, index=hours)

    def quiet(spec, df, side, look, state=None):
        state["rules"] = [("close > ma", False)]

    monkeypatch.setattr(market, "load_ohlcv", fetch)
    monkeypatch.setattr(hunt, "strategy_signal", quiet)
    out = picks.build(ctx, len(DAYS) - 1, build.day_frame(ctx, len(DAYS) - 1))
    assert calls and len(calls) == len(set(calls)), f"{len(calls)} downloads of {len(set(calls))} stocks"
    assert all(s["today"]["scanned"] == len(set(calls)) for s in out["strategies"])  # every strategy still saw each stock


def test_signals_keep_each_entry_rule_so_a_quiet_bar_can_be_explained():
    from edgewise.strategies.spec import build_signals, load_spec
    spec = load_spec(build.ROOT / "strategies" / "idx-52w-high-hold-v8.yaml")  # v7 was deleted in the app on 2026-11-28
    df = pd.DataFrame({"open": 100.0, "high": 101.0, "low": 99.0, "close": 100.0, "volume": 1e6},
                      index=pd.date_range("2024-01-01", periods=300, freq="B", tz="UTC"))
    sig = build_signals(spec, df)
    cols = [c for c in sig.columns if c.startswith("long_rule::")]
    assert len(cols) == len(spec.long.rules)
    assert bool(sig[cols].all(axis=1).iloc[-1]) == bool(sig["long_setup"].iloc[-1])


def test_ladder_keeps_small_targets_whole_and_caps_at_three():
    bands, tc = IDX["tick_size_bands"], {"max": 3, "min_gap_pct": 8}
    assert [t["label"] for t in picks.ladder(1000, 50, 120, 10, bands, tc)] == ["TP1"]         # +12%: one exit
    two = picks.ladder(1000, 50, 180, 10, bands, tc)                                          # +18%: +9%, +18%
    assert [round(t["gain_pct"]) for t in two] == [9, 18] and [t["lots"] for t in two] == [5, 5]
    six = picks.ladder(1000, 50, 600, 10, bands, tc)                                          # +60%: still three
    assert [round(t["gain_pct"]) for t in six] == [20, 40, 60] and [t["lots"] for t in six] == [3, 3, 4]
    assert len(picks.ladder(1000, 50, 600, 2, bands, tc)) == 2                                # 2 lots: 2 levels


def test_split_is_adjusted_with_the_exchange_reference_price(tmp_path, monkeypatch):
    ctx = _ctx(tmp_path, monkeypatch, N)
    c = ctx.p["close"][SPLIT_CODE]
    jump = abs(c.iloc[SPLIT_DAY] / c.iloc[SPLIT_DAY - 1] - 1)
    assert jump < 0.15, "the adjusted series has no 50% hole on the split day"
    assert ctx.p["adj"][SPLIT_CODE].iloc[SPLIT_DAY - 1] == pytest.approx(0.5)
    raw_before = ctx.bars(SPLIT_CODE, SPLIT_DAY - 1)["close"][SPLIT_DAY - 1]
    assert raw_before == pytest.approx(ctx.p["raw_close"][SPLIT_CODE].iloc[SPLIT_DAY - 1])  # what actually traded


def test_cost_formula_equals_the_full_distribution():
    rng = np.random.default_rng(5)
    n = 200
    c = 500 * np.exp(np.cumsum(rng.normal(0, 0.02, n)))
    df = pd.DataFrame({"open": c, "high": c * 1.02, "low": c * 0.98, "close": c,
                       "volume": rng.integers(1e6, 5e7, n).astype(float)}, index=pd.bdate_range("2025-01-01", periods=n))
    shares = 1e9
    slow = position_cost(df, shares, rows=2000)["average"]
    fast = signals.cost_mean(df[["high"]].rename(columns={"high": "X"}), df[["low"]].rename(columns={"low": "X"}),
                             (df[["volume"]] / shares).rename(columns={"volume": "X"}))["X"].iloc[-1]
    assert fast == pytest.approx(slow, rel=2e-3)  # the grid version is discretised; the closed form is exact


def test_simulate_idx_fill_rules():
    cfg = {**IDX, "slippage_ticks": 1}
    flat = np.array([1000.0, 1000.0, 1000.0, 1000.0])

    def bars(o, h, lo, c):
        return {"open": np.array(o, float), "high": np.array(h, float), "low": np.array(lo, float), "close": np.array(c, float)}

    # one bar touches stop and target: the stop is taken
    t = signals.simulate(bars([1000, 1000], [1000, 1100], [1000, 950], [1000, 1050]), 0, 960.0, 1080.0, 1, cfg)
    assert t["filled"] and t["why"] == "stop" and t["exit"] == 955.0 and t["entry"] == 1005.0  # a tick each way
    # target only
    t = signals.simulate(bars([1000, 1000], [1000, 1100], [1000, 990], [1000, 1050]), 0, 960.0, 1080.0, 1, cfg)
    assert t["why"] == "target" and t["exit"] == 1080.0 and t["ret"] == pytest.approx(1080 * 0.9975 / (1005 * 1.0015) - 1)
    # neither: out at the close, minus a tick
    t = signals.simulate(bars([1000, 1000], [1000, 1040], [1000, 990], [1000, 1020]), 0, 960.0, 1080.0, 1, cfg)
    assert t["why"] == "time" and t["exit"] == 1015.0
    # open at the upper price limit (+25% for this price): nobody sells, so no fill
    assert signals.simulate(bars([1000, 1250], [1000, 1250], [1000, 1250], [1000, 1250]), 0, 960.0, 1400.0, 1, cfg)["filled"] is False
    # the open is already through the stop: the plan is void
    assert signals.simulate(bars([1000, 950], [1000, 990], [1000, 940], [1000, 980]), 0, 960.0, 1080.0, 1, cfg)["filled"] is False
    # no next bar yet: not resolvable
    assert signals.simulate({k: flat[:1] for k in ("open", "high", "low", "close")}, 0, 960.0, 1080.0, 1, cfg) is None
    # a gap down through the stop on a later day exits at that open, not at the stop
    t = signals.simulate(bars([1000, 1000, 900], [1000, 1010, 910], [1000, 995, 880], [1000, 1005, 890]), 0, 960.0, 1100.0, 5, cfg)
    assert t["why"] == "stop" and t["days"] == 2 and t["exit"] == 895.0


def test_outside_bars_are_known_only_after_their_market_closes(tmp_path, monkeypatch):
    monkeypatch.setattr(data, "CACHE", tmp_path)
    _outside(40).to_parquet(tmp_path / "outside_daily.parquet")
    out = data.outside()
    day = DAYS[30]
    at_close = data.known_at(out, "^GSPC", data.decision_time(pd.DatetimeIndex([day])))
    next_morning = data.known_at(out, "^GSPC", data.decision_time(pd.DatetimeIndex([day]), "08:45", plus_days=1))
    assert pd.Timestamp(at_close["date"].iloc[0]) == DAYS[29]  # at 16:30 Jakarta the US has not traded that day
    assert pd.Timestamp(next_morning["date"].iloc[0]) == day
    same_day_asia = data.known_at(out, "^HSI", data.decision_time(pd.DatetimeIndex([day])))
    assert pd.Timestamp(same_day_asia["date"].iloc[0]) == day  # Hong Kong closes before Jakarta's 16:30


def test_swings_need_confirmation_and_harmonic_names():
    x = np.array([1, 2, 3, 9, 3, 2, 1, 2, 3, 4, 5, 6, 12], float)
    assert build.pivots(x, 3, True) == [3]  # the 12 at the end has no bars after it, so it is not a swing yet
    g = drawings.harmonic([100, 200, 138.2, 180, 121.4])  # XB .618, AC .677, BD 1.40, XD .786
    assert g["name"] == "Gartley" and g["ratios"]["XD"] == pytest.approx(0.786, abs=1e-3)
    assert drawings.harmonic([100, 200, 190, 195, 150])["name"] is None


def test_backtest_runs_on_the_brief_code_and_scores_it(tmp_path, monkeypatch):
    ctx = _ctx(tmp_path, monkeypatch, N)
    res = backtest.run(ctx, str(DAYS[270].date()), None)
    s = backtest.summarise(res, None, None, 1.0)
    base = s["picks"]["intraday"]["base"]
    assert s["sessions"] > 40 and base["trades"] > 40 and 0 <= base["win_rate"] <= 1
    assert s["picks"]["intraday"]["double"]["expectancy_r"] < s["picks"]["intraday"]["fees_only"]["expectancy_r"]
    # the shown bands carry the round 12 live correction; the model's own bands are scored beside them
    assert set(s["range"]) == {"50", "80", "50_model", "80_model"} and 0 <= s["range"]["80"]["both_held"] <= 1
    assert s["range"]["80_model"]["target"] == 0.8
    g = backtest.gates(s["picks"]["intraday"], s["picks"]["intraday"], {"min_trades": 100, "min_profit_factor": 1.3,
                       "max_drawdown_pct": 25, "min_expectancy_r": 0.15, "min_oos_to_is_ratio": 0.5,
                       "monte_carlo_dd95_max_pct": 35})
    assert set(g) >= {"min_trades", "must_survive_2x_costs"} and all("pass" in v for v in g.values())


def test_the_daily_writer_starts_with_the_api(monkeypatch):
    started = []
    monkeypatch.setattr(api.brief_daily, "start", lambda: started.append(1))
    with TestClient(api.app):
        pass
    assert started == [1]


def test_route_serves_the_saved_brief(tmp_path, monkeypatch):
    monkeypatch.setattr(build, "BRIEFS", tmp_path)
    monkeypatch.setattr(api.brief_daily, "morning", lambda d: None)
    c = TestClient(api.app)
    assert c.get("/api/brief").status_code == 404
    (tmp_path / "2026-11-20.json").write_text(json.dumps({"date": "2026-11-20", "night_known": None}))
    r = c.get("/api/brief")
    assert r.status_code == 200 and r.json()["date"] == "2026-11-20" and r.json()["dates"] == ["2026-11-20"]
    assert c.get("/api/brief", params={"date": "../x"}).status_code == 422
    assert c.get("/api/brief", params={"date": "2020-01-01"}).status_code == 404


def test_missing_exchange_open_keeps_the_real_range_and_takes_yahoos_open(tmp_path, monkeypatch):
    """The exchange leaves OpenPrice at 0 for a stock with no pre-opening match. The bar must keep its real high
    and low; the open comes from Yahoo when Yahoo has one, and is flagged unknown when it has not."""
    days = pd.bdate_range("2026-01-05", periods=3)
    row = {"prev": 1020.0, "open": 0.0, "high": 1040.0, "low": 990.0, "close": 1020.0, "volume": 5e6, "value": 5e9,
           "freq": 100.0, "fbuy": 0.0, "fsell": 0.0, "nr_value": 0.0, "listed": 1e9}
    pd.DataFrame([{"date": d, "code": code, "name": code, **row} for d in days for code in ("AAAA", "BBBB")]) \
        .to_parquet(tmp_path / "idx_official.parquet")
    # Yahoo's bars are split-adjusted (here half the price): only the open-to-close ratio is used
    pd.DataFrame({"open": 505.0, "high": 520.0, "low": 495.0, "close": 510.0, "volume": 1e7},
                 index=pd.MultiIndex.from_product([days, ["AAAA.JK"]], names=["date", "symbol"])) \
        .to_parquet(tmp_path / "idx_daily.parquet")
    monkeypatch.setattr(data, "CACHE", tmp_path)
    p = data.official_panel(min_sessions=1)
    assert (p["high"] == 1040).all().all() and (p["low"] == 990).all().all()
    assert (p["open"]["AAAA"] == 1010).all() and p["open_known"]["AAAA"].all()  # 505 / 510 x 1020
    assert (p["open"]["BBBB"] == 1020).all() and not p["open_known"]["BBBB"].any()  # reference price, flagged


def test_a_strategy_feeds_the_pick_list_its_yaml_kind_names(tmp_path, monkeypatch):
    """`kind: bagger` on daily bars feeds the bagger list, not swing; no kind falls back to the bars (1d swing, 1h intraday)."""
    from edgewise.screener import hunt

    files = {"a.yaml": "kind: bagger\ntimeframe: 1d\n", "b.yaml": "timeframe: 1d\n", "c.yaml": "timeframe: 1h\n"}
    for name, text in files.items():
        (tmp_path / name).write_text(text, encoding="utf-8")
    monkeypatch.setattr(picks, "ROOT", tmp_path)
    monkeypatch.setattr(hunt, "strategies_for", lambda market, grades: [
        {"spec": n, "name": n, "tf": "1h" if n == "c.yaml" else "1d", "grade_info": None} for n in files])
    kinds = {s["spec"]: s["kind"] for s in picks.strategies("C", grades=[])}
    assert kinds == {"a.yaml": "bagger", "b.yaml": "swing", "c.yaml": "intraday"}
    assert picks.PICK_KINDS == ("intraday", "swing", "bagger")


def test_managed_ladder_follows_the_strategys_partials():
    bands = IDX["tick_size_bands"]
    tps = picks.managed_ladder(1000, 50, 300, 10, bands, [{"at_r": 2, "pct": 33}, {"at_r": 4, "pct": 33}])
    assert [round(t["r"]) for t in tps] == [2, 4, 6] and [t["lots"] for t in tps] == [3, 3, 4]
    assert tps[-1]["full_exit"] and sum(t["lots"] for t in tps) == 10


def test_a_session_the_mac_slept_through_is_owed_until_its_brief_exists(monkeypatch, tmp_path):
    from datetime import datetime

    from edgewise.brief import daily

    monkeypatch.setattr(build, "BRIEFS", tmp_path)
    at = lambda s: datetime.fromisoformat(s).replace(tzinfo=daily.JKT)
    assert daily._owed(at("2026-12-07 23:48")) == "2026-12-07"   # woke after the 21:00 window: Monday is still owed
    assert daily._owed(at("2026-12-08 10:00")) == "2026-12-07"   # Tuesday before the close: still Monday
    assert daily._owed(at("2026-12-08 16:20")) == "2026-12-08"   # after the close it is Tuesday's
    assert daily._owed(at("2026-12-06 12:00")) == "2026-12-04"   # a Sunday owes Friday
    (tmp_path / "2026-12-07.json").write_text("{}")
    assert daily._owed(at("2026-12-08 10:00")) is None
