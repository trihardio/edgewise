"""Crypto hourly forecast (brief/crypto_hourly.py): no lookahead, the stored trees and bands, the live download's
closed-candle rule, the record (never rewritten, scored only once the hours are over) and the whole forecast. No network."""

from __future__ import annotations

import math

import numpy as np
import pandas as pd
import pytest

from edgewise.brief import crypto_hourly as ch
from edgewise.data import binance_budget

END = pd.Timestamp("2026-11-20 12:00", tz="UTC")


def inputs(end: pd.Timestamp = END, hours: int = 700) -> dict:
    idx = pd.date_range(end - hours * ch.H, end - ch.H, freq="h")
    rng = np.random.default_rng(5)
    c = pd.Series(60_000 * np.exp(np.cumsum(rng.normal(0, 0.004, hours))), idx)
    b = pd.DataFrame({"open": c.shift(1).fillna(c), "high": c * 1.004, "low": c * 0.996, "close": c, "volume": 10.0,
                      "quote_volume": rng.uniform(1e6, 2e6, hours), "taker": rng.uniform(0.4, 0.6, hours)})
    five = pd.date_range(idx[0], end, freq="5min")
    coins = [f"C{i}USDT" for i in range(50)]
    alt = pd.DataFrame({s: 10 * np.exp(np.cumsum(rng.normal(0, 0.006, hours))) for s in coins}, idx)
    return {"failed": [], "b": b, "q15": b[["open", "close", "taker"]], "prem": pd.Series(rng.normal(0, 1e-4, hours), idx),
            "fund": pd.Series(1e-4, pd.date_range(idx[0].ceil("8h"), end, freq="8h")),
            "oi": pd.Series(rng.uniform(9e4, 1e5, len(five)), five), "ls": pd.Series(rng.uniform(1, 2, len(five)), five),
            "alts": ch.basket(alt, {m: coins for m in set(idx.strftime("%Y-%m"))})}


def small_model() -> dict:
    g, r = ch.feature_groups(**{k: v for k, v in inputs().items() if k != "failed"}), ch.range_features(inputs()["b"], inputs()["alts"])
    out: dict = {"trained_to": "2026-11-01T00:00:00+00:00", "sides": {}}
    for side in ("btc", "alts"):
        cols, vc = list(ch.feature_frame(g[side])), list(r[side][0])
        names = ["close", "high", "low"] if side == "btc" else ["close"]
        out["sides"][side] = {
            "cols": cols, "range_cols": vc, "test": {str(h): {"hit": 0.53} for h in ch.HORIZONS},
            "direction": {str(h): {"base": 0.3, "trees": [[[-1, 0.0, 0, 0, 0, 0.1]]]} for h in ch.HORIZONS},
            "range": {f"{n}{h}": {"mu": [0.0] * len(vc), "sd": [1.0] * len(vc), "w": [0.0] * len(vc) + [math.log(0.01)], "q": [-1.0, 1.0]}
                      for n in names for h in ch.HORIZONS}}
    return out


@pytest.fixture
def store(tmp_path, monkeypatch):
    monkeypatch.setattr(ch, "LOG", tmp_path / "crypto-forecasts.csv")
    monkeypatch.setattr(ch, "_now", lambda: END.timestamp() + 60)
    return tmp_path


def test_no_feature_changes_when_later_data_is_removed():
    full, cut = {k: v for k, v in inputs().items() if k != "failed"}, 600
    end = full["b"].index[cut]  # the last kept candle closes here
    part = {k: v[v.index < end] for k, v in full.items()}
    a, b = ch.feature_groups(**full), ch.feature_groups(**part)
    for side in a:
        x, y = ch.feature_frame(a[side]).iloc[:cut], ch.feature_frame(b[side])
        pd.testing.assert_frame_equal(x, y, check_freq=False)
    ra, rb = ch.range_features(full["b"], full["alts"]), ch.range_features(part["b"], part["alts"])
    for side in ra:
        pd.testing.assert_frame_equal(ra[side][0].iloc[:cut], rb[side][0], check_freq=False)


def test_open_interest_must_be_five_minutes_old_at_the_close():
    idx = pd.DatetimeIndex([END - ch.H])
    s = pd.Series([1.0, 2.0, 3.0], [END - pd.Timedelta(minutes=10), END - pd.Timedelta(minutes=5), END])
    assert ch.at_close(s, idx, pd.Timedelta(minutes=5)).iloc[0] == 2.0
    assert np.isnan(ch.at_close(s, idx + pd.Timedelta(hours=12), pd.Timedelta(minutes=5)).iloc[0])  # too old to use


def test_a_tree_goes_left_at_the_threshold_and_sends_missing_values_where_it_was_told():
    tree = [[0, 1.5, 1, 2, 0, 0.0], [-1, 0.0, 0, 0, 0, -2.0], [-1, 0.0, 0, 0, 0, 2.0]]
    p = lambda v, miss=0: ch.tree_chance({"base": 0.0, "trees": [[[*tree[0][:4], miss, 0.0], *tree[1:]]]}, np.array([v]))
    low, high = 1 / (1 + math.exp(2)), 1 / (1 + math.exp(-2))
    assert p(1.5) == pytest.approx(low) and p(1.6) == pytest.approx(high)
    assert p(np.nan) == pytest.approx(high) and p(np.nan, 1) == pytest.approx(low)


def test_bands_scale_with_the_volatility_forecast():
    m = {"mu": [1.0], "sd": [2.0], "w": [0.5, math.log(0.01)], "q": [-1.2, 1.1]}
    assert ch.band(m, np.array([1.0])) == pytest.approx((-0.012, 0.011))
    assert ch.band(m, np.array([3.0]))[1] == pytest.approx(0.011 * math.exp(0.5))


def test_a_call_needs_55_percent_either_way():
    assert [ch.call_of(p) for p in (0.55, 0.549, 0.5, 0.451, 0.45)] == ["up", None, None, None, "down"]


def test_klines_keep_only_candles_closed_by_the_end_and_page_on(monkeypatch):
    asked = []

    def fake(path, **q):
        asked.append(q)
        first = q["startTime"] // 3_600_000
        return [[(first + i) * 3_600_000, 1, 2, 0.5, 1.5, 10, 0, 100, 5, 4, 40, 0] for i in range(q["limit"])]
    monkeypatch.setattr(ch, "_json", fake)
    df = ch.klines("BTCUSDT", "1h", END - 1500 * ch.H, END + pd.Timedelta(minutes=30))  # the candle from END is still open
    assert df.index[-1] == END - ch.H and len(df) == 1500 and df.index.is_unique and df["taker"].iloc[0] == 0.4
    assert len(asked) == 2 and asked[1]["limit"] == 501


def test_the_forecast_calls_bands_and_outputs(store, monkeypatch):
    asked = []
    monkeypatch.setattr(ch, "live_inputs", lambda end: asked.append(end) or inputs(end))
    monkeypatch.setattr(ch, "model", small_model)
    monkeypatch.setattr("edgewise.brief.conformal.config", dict)  # the model's own bands (D-183 has its own tests)
    f = ch.forecast(END.timestamp() + 47 * 60)
    assert asked == [END] and f["as_of"] == END.timestamp() and f["errors"] == []
    assert len(f["candles"]) == 24 and f["candles"][-1][0] == (END - ch.H).timestamp() and f["candles"][-1][4] == f["price"]
    btc, alts = f["sides"]["btc"], f["sides"]["alts"]
    assert [r["h"] for r in btc["hours"]] == [1, 2, 3, 4] and btc["record"] is None  # nothing has finished yet
    r = btc["hours"][0]
    assert r["p_up"] == pytest.approx(1 / (1 + math.exp(-0.4))) and r["call"] == "up" and r["test"] == {"hit": 0.53}
    assert r["close"] == pytest.approx([math.expm1(-0.01) * 100, math.expm1(0.01) * 100]) and "high" in r and "high" not in alts["hours"][0]


def test_an_old_fit_late_open_interest_and_too_few_alts_are_reported(store, monkeypatch):
    late = inputs()
    late["oi"] = late["oi"][late["oi"].index < END - pd.Timedelta(hours=2)]
    late["alts"] = late["alts"].assign(n=30)
    late["failed"] = ["AUSDT", "BUSDT"]
    monkeypatch.setattr(ch, "live_inputs", lambda end: late)
    monkeypatch.setattr(ch, "model", lambda: {**small_model(), "trained_to": "2026-07-01T00:00:00+00:00"})
    f = ch.forecast(END.timestamp())
    assert "alts" not in f["sides"] and "btc" in f["sides"]
    assert any("refit" in e for e in f["errors"]) and any("open interest missing or late" in e for e in f["errors"])
    assert any("30 of 50 alts" in e for e in f["errors"])
    assert any("no candles for 2 alts (AUSDT, BUSDT)" in e for e in f["errors"])


def test_coin_requests_wait_for_the_budget_in_their_own_threads_and_failures_are_listed(monkeypatch, tmp_path):
    seen = []

    def fake(path, **q):
        if path == "/fapi/v1/fundingRate":
            return [{"fundingRate": "0.0001", "fundingTime": q["startTime"]}]
        if path.startswith("/futures/data"):
            return [{"timestamp": q["startTime"], "sumOpenInterest": "1", "longShortRatio": "1"}]
        if q["symbol"].startswith("C"):
            seen.append(getattr(binance_budget._local, "bulk", False))
        if q["symbol"] == "C7USDT":
            raise binance_budget.Busy(30)
        step = {"1h": 3_600_000, "15m": 900_000}[q["interval"]]
        return [[q["startTime"] + i * step, 1, 2, 0.5, 1.5, 10, 0, 100, 5, 4, 40, 0] for i in range(q["limit"])]
    monkeypatch.setattr(ch, "_json", fake)
    monkeypatch.setattr(ch, "members", lambda months: {m: [f"C{i}USDT" for i in range(50)] for m in months})
    inp = ch.live_inputs(END, 200)
    assert inp["failed"] == ["C7USDT"] and inp["alts"]["n"].iloc[-1] == 49
    assert len(seen) == 50 and all(seen)  # every coin request, in a worker thread, was one that waits


def test_the_record_keeps_the_first_forecast_and_scores_only_finished_hours(store):
    idx = pd.date_range(END - 5 * ch.H, END + 4 * ch.H, freq="h")
    ret = {"btc": pd.Series(0.01, idx)}  # every hour rises 1%
    side = lambda p: {"btc": {"hours": [{"h": h, "p_up": p, "close": [-0.5, 1.5]} for h in (1, 2)]}}
    known = lambda end: {"btc": ret["btc"][ret["btc"].index < end]}
    assert ch._log(END, side(0.6), known(END)) == {}
    assert ch._log(END, side(0.1), known(END)) == {}  # the same hour again must not change what was said
    got = ch._log(END + ch.H, side(0.4), known(END + ch.H))["btc"]
    assert got == {"n": 1, "hit_pct": 100.0, "calls": 1, "calls_hit_pct": 100.0, "band_pct": 100.0}
    log = pd.read_csv(ch.LOG)
    first = log[log["as_of"] == END.timestamp()]
    assert first["p_up"].tolist() == [0.6, 0.6] and first["y"].iloc[0] == pytest.approx(0.01) and np.isnan(first["y"].iloc[1])
    got = ch._log(END + 2 * ch.H, {}, known(END + 2 * ch.H))["btc"]
    assert got["n"] == 2 and got["hit_pct"] == 50.0  # the second said down
    assert pd.read_csv(ch.LOG)["y"].iloc[1] == pytest.approx(0.02)  # two hours


def test_a_forecast_made_after_its_hour_closed_is_logged_but_not_scored(store, monkeypatch):
    ret = {"btc": pd.Series(0.01, pd.date_range(END, END + 4 * ch.H, freq="h"))}
    side = {"btc": {"hours": [{"h": 1, "p_up": 0.6, "close": [-0.5, 1.5]}]}}
    ch._log(END, side, ret)
    monkeypatch.setattr(ch, "_now", lambda: (END + 2 * ch.H).timestamp())  # the second is an hour late
    got = ch._log(END + ch.H, side, ret)
    log = pd.read_csv(ch.LOG)
    assert len(log) == 2 and log["made_at"].notna().all()
    assert ch._log(END + 2 * ch.H, {}, ret)["btc"]["n"] == 1 and got["btc"]["n"] == 1
    old = log.drop(columns="made_at").assign(y=0.01)
    assert ch.score_log(old)["btc"]["n"] == 2  # rows from before the stamp was kept still count
