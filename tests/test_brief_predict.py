"""IHSG direction model, Monte Carlo simulation and the day's story: timing rules and maths on made-up data (no network)."""

import numpy as np
import pandas as pd
import pytest
from fastapi.testclient import TestClient

import edgewise.api.app as api
from edgewise.brief import predict, story


def prices(n=3000, seed=1, start="2010-01-04"):
    """Random-walk closes for the IHSG and every driver on business days, with a high and low for the IHSG."""
    rng = np.random.default_rng(seed)
    idx = pd.bdate_range(start, periods=n)
    px = pd.DataFrame({s: 100 * np.exp(np.cumsum(rng.normal(0, 0.01, n))) for s in predict.SYMBOLS}, index=idx)
    px[f"{predict.INDEX}:high"], px[f"{predict.INDEX}:low"] = px[predict.INDEX] * 1.006, px[predict.INDEX] * 0.994
    for s in predict.ASIA_OPEN:  # each morning's opening print: the close before it and a gap
        px[f"{s}:open"] = px[s].shift(1) * (1 + rng.normal(0, 0.004, n))
    return px


def at(day, hhmm, tz="Asia/Jakarta"):
    return (day + pd.Timedelta(f"{hhmm}:00")).tz_localize(tz).tz_convert("UTC")


def test_an_unfinished_bar_is_never_read_as_a_close():
    px = prices(300)
    day = px.index[-1]
    noon_ny = (day + pd.Timedelta(hours=12)).tz_localize("America/New_York").tz_convert("UTC")  # 00:00 Jakarta next day
    cut = predict.finished(px, now=noon_ny)
    assert np.isnan(cut["^GSPC"].iloc[-1]) and np.isnan(cut["CL=F"].iloc[-1])  # the US session is still trading
    assert cut[predict.INDEX].iloc[-1] == px[predict.INDEX].iloc[-1] and cut["^N225"].iloc[-1] == px["^N225"].iloc[-1]  # Asia is done
    assert cut["^GSPC"].iloc[-2] == px["^GSPC"].iloc[-2]
    after = (day + pd.Timedelta(hours=17, minutes=1)).tz_localize("America/New_York").tz_convert("UTC")
    assert predict.finished(px, now=after)["^GSPC"].iloc[-1] == px["^GSPC"].iloc[-1]


def test_each_feature_uses_only_what_was_public_at_its_time():
    px = prices(900)
    f = predict.features(px)
    d = f.index[600]
    spx = px["^GSPC"].pct_change()
    assert f.at[d, "e_spx_r1"] == pytest.approx(spx.shift(1).at[d])  # evening of D: the US session dated D has not happened
    assert f.at[d, "m_spx"] == pytest.approx(spx.at[d])               # 08:45 next morning: it has
    assert f.at[d, "e_nikkei_r1"] == pytest.approx(px["^N225"].pct_change().at[d])  # Tokyo closed before 16:30 Jakarta
    assert f.at[d, "e_usdidr_r1"] == pytest.approx(px["IDR=X"].pct_change().shift(1).at[d])
    assert f.at[d, "y_next"] == pytest.approx(px[predict.INDEX].pct_change().shift(-1).at[d])
    assert f.at[d, "y_after"] == pytest.approx(px[predict.INDEX].pct_change().shift(-2).at[d])
    assert f.at[d, "y_week"] == pytest.approx(px[predict.INDEX].shift(-5).at[d] / px[predict.INDEX].at[d] - 1)
    later = px.copy()
    later.loc[later.index > d] *= 1.5  # the future changes
    g = predict.features(later)
    e = [c for c in f.columns if c.startswith("e_")]
    pd.testing.assert_frame_equal(f.loc[:d, e], g.loc[:d, e])
    m = [c for c in f.columns if c.startswith("m_")]
    pd.testing.assert_frame_equal(f.loc[:f.index[599], m], g.loc[:f.index[599], m])
    holiday = px.copy()
    holiday.loc[d, "^N225"] = np.nan  # Tokyo shut that day: yesterday's Tokyo move is not today's news
    assert predict.features(holiday).at[d, "e_nikkei_r1"] == 0.0
    override = px[predict.INDEX].copy()
    override.iloc[-1] *= 1.02  # the exchange's own close wins over Yahoo's
    assert predict.features(px, override)["close"].iloc[-1] == pytest.approx(override.iloc[-1])


def test_asian_opening_gap_is_read_only_once_it_is_public():
    px = prices(900)
    f = predict.features(px)
    d, t = f.index[600], f.index[601]
    want = np.mean([px[f"{s}:open"].at[t] / px[s].at[d] - 1 for s in predict.ASIA_OPEN])
    assert f.at[d, "m_asia_open"] == pytest.approx(want)  # row D: the opens of the next session T against the closes of D
    shut = px.copy()
    shut.loc[t, ["^N225", "^N225:open"]] = np.nan  # Tokyo shut on T: left out, the other two carry the gap
    two = np.mean([px[f"{s}:open"].at[t] / px[s].at[d] - 1 for s in predict.ASIA_OPEN[1:]])
    assert predict.features(shut).at[d, "m_asia_open"] == pytest.approx(two)
    assert "m_asia_open" not in predict.features(px.drop(columns="^TWII:open"))  # one market's opens missing: no column
    # the morning of T: an open is blank until 08:20 Jakarta; its close stays blank until that market shuts
    opens = [f"{s}:open" for s in predict.ASIA_OPEN]
    early, ready = predict.finished(px.loc[:t], now=at(t, "08:19")), predict.finished(px.loc[:t], now=at(t, "08:45"))
    assert early[opens].iloc[-1].isna().all() and predict.features(early).at[d, "m_asia_open"] == 0.0
    assert predict.features(ready).at[d, "m_asia_open"] == pytest.approx(want) and ready[list(predict.ASIA_OPEN)].iloc[-1].isna().all()
    assert predict.asia_open_in(ready, d) and not predict.asia_open_in(early, d)
    hole = ready.copy()
    hole.loc[d, "^KS11"] = np.nan  # Yahoo lost yesterday's Seoul close: its gap would span two sessions
    assert not predict.asia_open_in(hole, d)
    # the column belongs to the 08:45 next-session model and to no other
    assert "m_asia_open" in predict.columns(f, "morning", "next") and "m_asia_open" not in predict.columns(f, "morning", "next", opens=False)
    assert not any("m_asia_open" in predict.columns(f, w, h) for w, h in (("evening", "next"), ("morning", "after"), ("morning", "week")))


def test_walk_forward_finds_a_signal_planted_on_the_asian_open_and_none_from_the_day_after(monkeypatch):
    monkeypatch.setattr(predict, "MIN_TRAIN", 400)
    monkeypatch.setattr(predict, "REFIT", 200)
    f = predict.features(prices(1600, seed=5))
    rng = np.random.default_rng(0)
    f["y_next"] = 0.004 * np.sign(f["m_asia_open"]) + rng.normal(0, 0.006, len(f))
    found = predict.evaluate(predict.walk_forward(f, "morning", "next"))
    blind = predict.evaluate(predict.walk_forward(f, "morning", "next", cols=predict.columns(f, "morning", "next", opens=False)))
    assert found["hit"] > 0.65 and abs(blind["hit"] - 0.5) < 0.06
    f["y_next"] = 0.004 * np.sign(f["m_asia_open"].shift(-1).fillna(0)) + rng.normal(0, 0.006, len(f))  # tomorrow's opens
    assert abs(predict.evaluate(predict.walk_forward(f, "morning", "next"))["hit"] - 0.5) < 0.06


def test_call_switches_to_the_model_with_the_asian_opens_when_they_are_in():
    px = prices(3000)
    t = px.index[-1]
    morning = predict.finished(px, now=at(t, "08:45"))
    v = predict.call_view(morning, morning[predict.INDEX].dropna())
    nxt = v["horizons"][0]
    assert v["asia_open_in"] is True and v["date"] == px.index[-2].date().isoformat() and "if_night" not in nxt
    assert nxt["morning"]["record"]["n"] > 100 and 0 < nxt["morning"]["p_up"] < 1


def test_walk_forward_learns_a_real_signal_and_finds_none_in_noise(monkeypatch):
    monkeypatch.setattr(predict, "MIN_TRAIN", 400)
    monkeypatch.setattr(predict, "REFIT", 200)
    px = prices(1600, seed=4)
    f = predict.features(px)
    rng = np.random.default_rng(0)
    f["y_next"] = 0.004 * np.sign(f["m_spx"]) + rng.normal(0, 0.006, len(f))  # the US night moves the next close
    wf = predict.walk_forward(f, "morning", "next")
    assert wf["p"].iloc[:400].isna().all() and wf["p"].iloc[400:].notna().all()
    rec = predict.evaluate(wf, f["e_ihsg_r1"])
    assert rec["hit"] > 0.65 > rec["always_up"] and rec["brier"] < rec["brier_base"]
    assert [t["edge"] for t in rec["tiers"]] == list(predict.TIERS) and rec["tiers"][-1]["hit"] > rec["hit"]  # surer calls hit more
    mc = predict.monte_carlo(wf, runs=2000)
    assert mc["interval"][0] < mc["hit"] < mc["interval"][1] and mc["edge_interval"][0] > 0 and mc["p_value"] < 0.01
    noise = predict.walk_forward(f, "evening", "next")  # the evening columns hold nothing about this outcome
    nmc = predict.monte_carlo(noise, runs=2000)
    assert abs(predict.evaluate(noise)["hit"] - 0.5) < 0.06 and nmc["edge_interval"][0] <= 0
    changed = f.copy()
    changed.loc[changed.index[1000]:, "y_next"] *= -1  # later outcomes flip: forecasts made before they existed must not move
    again = predict.walk_forward(changed, "morning", "next")
    assert np.allclose(wf["p"].iloc[400:1000], again["p"].iloc[400:1000])
    week = predict.walk_forward(f, "evening", "week")
    assert week.attrs["model"]["trained_to"] <= f.index[-1 - 5 - ((len(f) - 400) % 200 or 200)]  # 5-session outcomes end 5 rows earlier


def test_simulation_is_repeatable_ordered_and_honest_on_its_own_kind_of_data():
    rng = np.random.default_rng(8)
    n, h, r = 2400, 1e-4, []
    for _ in range(n):  # GARCH returns with fat-tailed shocks
        x = np.sqrt(h) * rng.standard_t(5) / np.sqrt(5 / 3)
        r.append(x)
        h = 4e-6 + 0.10 * x * x + 0.86 * h
    close = pd.Series(5000 * np.exp(np.cumsum(r)), index=pd.bdate_range("2015-01-01", periods=n))
    s = predict.simulate(close, days=10, paths=3000, seed=1)
    assert s == predict.simulate(close, days=10, paths=3000, seed=1) and len(s["sample"]) == 40 and len(s["bands"]["p50"]) == 10
    for d in range(10):
        row = [s["bands"][k][d] for k in ("p5", "p25", "p50", "p75", "p95")]
        assert row == sorted(row)
    assert s["bands"]["p95"][9] - s["bands"]["p5"][9] > s["bands"]["p95"][0] - s["bands"]["p5"][0]  # the range widens with time
    assert s["touch"]["down10"] <= s["touch"]["down5"] and [a["days"] for a in s["at"]] == [1, 2, 5, 10]
    assert "_levels" not in s and predict.simulate(close, days=5, paths=500, raw=True)["_levels"].shape == (500, 5)
    chk = predict.simulate_check(close, days=5, every=21, since="2019-01-01", paths=800, window=1200)
    assert chk["n"] > 40 and 0.82 <= chk["inside90"] <= 0.97 and 0.38 <= chk["inside50"] <= 0.62
    with pytest.raises(predict.DataError):
        predict.simulate(close.iloc[:300])


def test_levels_structure_and_candle_read_plain_bars():
    up = np.r_[np.linspace(110, 100, 15), np.linspace(100, 130, 40), np.linspace(130, 115, 20), np.linspace(115, 150, 40),
               np.linspace(150, 138, 20)]  # two rising lows (100, 115) and two rising highs (130, 150), then a pullback
    h, lo, c = up + 1, up - 1, up
    cands = story.candidates(h, lo, c, {"band low": 137.0})
    kinds = {k for _, k in cands}
    assert {"swing high", "swing low", "MA20", "MA50", "Fib 61.8%", "pivot S1", "band low"} <= kinds
    fib = {k: p for p, k in cands}
    assert fib["Fib 50.0%"] == pytest.approx((151 + 114) / 2, abs=0.6)  # half-way back along the last confirmed leg (114 to 151)
    lv = story.merged(cands + [(137.2, "second method")], float(c[-1]))
    assert all(g["price"] < c[-1] for g in lv["supports"]) and all(g["price"] > c[-1] for g in lv["resistances"])
    both = next(g for g in lv["supports"] if "band low" in g["kinds"])
    assert both["methods"] == len(both["kinds"]) >= 2 and "second method" in both["kinds"]  # within 0.35%: one level, each method counted
    st = story.structure(h, lo, c)
    assert "uptrend" in st["dow"] and st["leg"]["up"] and 0.3 < st["leg"]["retraced"] < 0.4 and st["swings"][-1]["kind"] == "high"
    ix = pd.DataFrame({"open": c - 0.8, "high": h, "low": lo, "close": c}, index=pd.bdate_range("2024-01-01", periods=len(c)))
    cd = story.candle(ix)
    assert cd["close_in_range"] == pytest.approx(0.5) and "up candle" in cd["text"]
    rng = np.random.default_rng(2)
    walk = 100 * np.exp(np.cumsum(rng.normal(0, 0.01, 900)))
    bars = pd.DataFrame({"high": walk * 1.007, "low": walk * 0.993, "close": walk}, index=pd.bdate_range("2012-01-02", periods=900))
    ls = story.level_study(bars, since="2012-01-02")
    assert ls["kinds"] and all(0 <= v["held"] <= 1 and 0 <= v["placebo"] <= 1 and v["touches"] >= 100 for v in ls["kinds"].values())
    assert sum(v["gap_low"] <= 0 <= v["gap_high"] for v in ls["kinds"].values()) >= len(ls["kinds"]) - 2  # a random walk has no real levels


@pytest.fixture
def client():
    api._cache.clear()
    yield TestClient(api.app)
    api._cache.clear()


def test_call_and_simulation_routes(client, monkeypatch):
    px = prices(3000)
    monkeypatch.setattr(predict, "download", lambda refresh=False, ttl_hours=3: px)
    monkeypatch.setattr(predict, "official_close", lambda: None)
    c = client.get("/api/brief/call")
    assert c.status_code == 200
    v = c.json()
    assert [h["key"] for h in v["horizons"]] == ["next", "after", "week"] and v["night_in"] is True and len(v["largest_moves"]) == 12
    nxt = v["horizons"][0]
    assert 0 < nxt["evening"]["p_up"] < 1 and nxt["evening"]["record"]["n"] > 100 and len(nxt["if_night"]) == 5
    assert nxt["evening"]["edge"] is False  # random walks: the record must not claim an edge
    s = client.get("/api/brief/simulation", params={"days": 10}).json()
    assert s["days"] == 10 and s["check"]["n"] > 0 and len(s["bands"]["p5"]) == 10
    assert client.get("/api/brief/simulation", params={"days": 2}).status_code == 422


def test_hourly_clean_filter_reads_a_session_not_a_bar(monkeypatch):
    """Yahoo's 09:00 IDX bar has no volume on most days. The 'no zero-volume session' rule must still pass on hourly
    bars for a stock that trades every session, and still refuse one that did not trade for a whole session."""
    from edgewise.backtest import pumps
    from edgewise.strategies.expr import Evaluator

    monkeypatch.setattr(pumps, "config", lambda market: {"no_zero_volume_days": 5})
    assert pumps.filter_rules("idx", 1) == ["lowest(volume, 5) > 0"]  # daily bars: unchanged
    (rule,) = pumps.filter_rules("idx", 7)
    idx = pd.date_range("2026-01-05 02:00", periods=7 * 12, freq="h", tz="UTC")
    vol = np.tile([0, 5e5, 4e5, 3e5, 3e5, 4e5, 6e5], 12).astype(float)  # the first bar of each session is empty
    df = pd.DataFrame({"open": 100.0, "high": 101.0, "low": 99.0, "close": 100.0, "volume": vol}, index=idx)
    assert bool(Evaluator(df).eval(rule).iloc[-1])
    halted = df.copy()
    halted.iloc[-14:-7, halted.columns.get_loc("volume")] = 0.0  # one whole session without a trade
    assert not bool(Evaluator(halted).eval(rule).iloc[-1])
