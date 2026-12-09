"""Crypto brief: every check's vote on each side of its threshold, null handling, groups, verdict, basket, causality,
saved briefs (key validation, atomic save, latest), live vs daily, and the scheduler. No network."""

import json
import re
import time
import zlib
from datetime import UTC, datetime

import numpy as np
import pandas as pd
import pytest

from edgewise.brief import crypto

T = crypto.config()["thresholds"]
V = crypto.config()["verdict"]


def frame(closes, volume=1000.0, start="2024-01-01"):
    idx = pd.date_range(start, periods=len(closes), freq="D", tz="UTC")
    c = pd.Series(np.asarray(closes, dtype=float), index=idx)
    return pd.DataFrame({"open": c.shift(1).fillna(c), "high": c * 1.01, "low": c * 0.99, "close": c,
                         "volume": volume if np.isscalar(volume) else np.asarray(volume, dtype=float)}, index=idx)


def vote(df, cid, row=-1):
    return crypto.btc_checks(df, t=T)[cid]["vote"].iloc[row]


# ── each check on each side of its threshold ───────────────────────────────────────────────────────────────────
def test_price_vs_200_day_and_50_vs_200():
    up, down = frame(np.linspace(100, 300, 260)), frame(np.linspace(300, 100, 260))
    assert vote(up, "ma200") == 1 and vote(down, "ma200") == -1
    assert vote(up, "ma50_200") == 1 and vote(down, "ma50_200") == -1
    assert np.isnan(vote(frame(np.linspace(100, 300, 150)), "ma200"))  # not enough history: null, not neutral


def test_momentum_band():
    def last(pct):
        c = np.full(60, 100.0)
        c[-1] = 100 * (1 + pct / 100)
        return vote(frame(c), "momentum")
    assert last(2.01) == 1 and last(1.99) == 0 and last(0.0) == 0 and last(-1.99) == 0 and last(-2.01) == -1


def test_weekly_close_vs_both_averages():
    def run(w):  # 40 flat weeks, 5 weeks higher, then one week closing at w (each week flat at its close)
        weeks = [100.0] * 40 + [120.0] * 5 + [w]
        return crypto.btc_checks(frame(np.repeat(weeks, 7), start="2023-01-02"), t=T)["weekly"].iloc[-1]
    seen = set()
    for w in np.linspace(80, 140, 121):
        r = run(w)
        hi, lo = max(r["n2"], r["n3"]), min(r["n2"], r["n3"])
        assert r["vote"] == (1 if w > hi else -1 if w < lo else 0)
        seen.add(r["vote"])
    assert seen == {1.0, 0.0, -1.0}  # all three outcomes occur across the sweep


def test_swing_structure_higher_lower_and_mixed():
    t = np.arange(140)
    wave = np.sin(t * 2 * np.pi / 20)
    bull = frame(np.linspace(100, 200, 140) + 8 * wave)
    bear = frame(np.linspace(200, 100, 140) + 8 * wave)
    mixed = frame(150 + (5 + 0.3 * t) * wave)  # highs rise, lows fall
    for df in (bull, bear, mixed):
        df["high"], df["low"] = df["close"], df["close"]
    assert vote(bull, "structure") == 1 and vote(bear, "structure") == -1 and vote(mixed, "structure") == 0


def test_swing_needs_five_bars_to_confirm():
    t = np.arange(140)
    df = frame(np.linspace(100, 200, 140) + 8 * np.sin(t * 2 * np.pi / 20))
    df["high"], df["low"] = df["close"], df["close"]
    ph = crypto.structure._pivots(df["high"], 5, "high").dropna()
    assert all((df["high"] == df["high"].rolling(11, center=True).max()).iloc[df.index.get_loc(i) - 5] for i in ph.index)
    # a spike on the last bar is not a swing yet: it cannot change the structure vote
    spiked = df.copy()
    spiked.iloc[-1, spiked.columns.get_loc("high")] *= 3
    assert vote(spiked, "structure") == vote(df, "structure")


def test_on_balance_volume_vs_its_average():
    up = frame(np.linspace(100, 200, 60))
    down = frame(np.linspace(200, 100, 60))
    assert vote(up, "volume") == 1 and vote(down, "volume") == -1


def test_funding_thresholds():
    df = frame(np.linspace(100, 110, 40))

    def f(rate):
        i = pd.date_range("2024-01-20", "2024-02-09", freq="8h", tz="UTC")
        return crypto.btc_checks(df, funding=pd.Series(rate, index=i), t=T)["funding"]["vote"].iloc[-1]
    assert f(0.00031) == -1 and f(0.00029) == 0 and f(0.0001) == 0 and f(0.0) == 0 and f(-0.0001) == 1


def test_funding_needs_a_full_seven_days():
    df = frame(np.linspace(100, 110, 40))
    i = pd.date_range("2024-02-05", "2024-02-09", freq="8h", tz="UTC")  # 5 days only
    assert np.isnan(crypto.btc_checks(df, funding=pd.Series(0.0004, index=i), t=T)["funding"]["vote"].iloc[-1])


def test_fear_and_greed_is_contrarian_and_inclusive():
    df = frame(np.linspace(100, 110, 10))

    def f(v):
        return crypto.btc_checks(df, fng=pd.Series(float(v), index=df.index), t=T)["fng"]["vote"].iloc[-1]
    assert f(20) == 1 and f(21) == 0 and f(79) == 0 and f(80) == -1 and f(5) == 1 and f(95) == -1


def test_missing_sources_vote_null_not_neutral():
    c = crypto.btc_checks(frame(np.linspace(100, 200, 260)), funding=None, fng=None, t=T)
    assert c["funding"]["vote"].isna().all() and c["fng"]["vote"].isna().all()


# ── the alt basket ──────────────────────────────────────────────────────────────────────────────────────────────
def coins(n_days=260, **cols):
    idx = pd.date_range("2024-01-01", periods=n_days, freq="D", tz="UTC")
    return pd.DataFrame({k: v(np.arange(n_days)) if callable(v) else v for k, v in cols.items()}, index=idx)


def test_basket_ignores_a_coin_that_joins():
    closes = coins(10, A=lambda i: 100 * 1.01 ** i, B=lambda i: np.where(i >= 5, 1000 * 1.0 ** i, np.nan))
    idx, r = crypto.basket(closes, pd.DataFrame(True, index=closes.index, columns=closes.columns))
    assert r.iloc[5] == pytest.approx(0.01)  # B's first close has no previous close: it adds no jump
    assert r.iloc[6] == pytest.approx((0.01 + 0.0) / 2)  # from the next day it counts
    assert np.isnan(idx.iloc[0]) and np.isnan(r.iloc[0]) and idx.iloc[1] == pytest.approx(1.01)  # starts at its first return


def test_basket_only_counts_members():
    closes = coins(6, A=lambda i: 100 * 1.02 ** i, B=lambda i: 100 * 0.9 ** i)
    member = pd.DataFrame({"A": True, "B": False}, index=closes.index)
    _, r = crypto.basket(closes, member)
    assert r.iloc[3] == pytest.approx(0.02)


def alt_votes(rets, member=None, btc=None):
    closes = coins(260, **{f"C{i}": (lambda k, g=g: 100 * (1 + g) ** k) for i, g in enumerate(rets)})
    btc_close = pd.Series(100 * (1 + (btc or 0.0)) ** np.arange(260), index=closes.index)
    mem = pd.DataFrame(True, index=closes.index, columns=closes.columns) if member is None else member
    return crypto.alt_checks(closes, mem, btc_close, None, T, min_coins=3)


def test_alt_checks_both_sides():
    up = alt_votes([0.004] * 12, btc=0.001)
    down = alt_votes([-0.004] * 12, btc=-0.001)
    for cid in ("trend50", "trend200", "breadth", "mom30"):
        assert up[cid]["vote"].iloc[-1] == 1 and down[cid]["vote"].iloc[-1] == -1, cid
    assert up["beat"]["vote"].iloc[-1] == 1  # every coin beats a slower Bitcoin
    assert down["beat"]["vote"].iloc[-1] == -1  # none does
    assert np.isnan(up["btc"]["vote"].iloc[-1])  # no Bitcoin verdict handed in: null
    assert up["ethbtc"]["vote"].isna().all()  # no ETHUSDT column: null


def test_breadth_and_beat_need_min_coins():
    c = alt_votes([0.004, 0.004])  # 2 coins < min_coins 3
    assert c["breadth"]["vote"].isna().all() and c["beat"]["vote"].isna().all()


def test_breadth_threshold_sides():
    def share(n_up, n=20):
        closes = coins(120, **{f"C{i}": ((lambda k: 100 + 0.5 * k) if i < n_up else (lambda k: 100 - 0.5 * k)) for i in range(n)})
        mem = pd.DataFrame(True, index=closes.index, columns=closes.columns)
        btc = pd.Series(100.0, index=closes.index)
        return crypto.alt_checks(closes, mem, btc, None, T, 3)["breadth"].iloc[-1]
    assert share(12)["vote"] == 1 and share(12)["n1"] == 60  # 60% > 55
    assert share(11)["vote"] == 0 and share(11)["n1"] == 55  # exactly 55: not above it
    assert share(9)["vote"] == 0 and share(9)["n1"] == 45  # exactly 45: not below it
    assert share(8)["vote"] == -1  # 40%


# ── groups and verdict ──────────────────────────────────────────────────────────────────────────────────────────
def checks_of(**votes):
    n = 3
    return {k: pd.DataFrame({"vote": pd.Series(v if isinstance(v, list) else [v] * n, dtype=float)}) for k, v in votes.items()}


def test_a_group_votes_once_and_ties_are_neutral():
    groups = [("g1", "G1", ["a", "b", "c"]), ("g2", "G2", ["d"]), ("g3", "G3", ["e", "f"]), ("g4", "G4", ["g", "h"])]
    gv = crypto.group_votes(checks_of(a=1, b=1, c=1, d=-1, e=1, f=-1, g=np.nan, h=np.nan), groups)
    assert gv.iloc[0].to_dict()["g1"] == 1  # three bull checks are one bull vote
    assert gv.iloc[0]["g2"] == -1 and gv.iloc[0]["g3"] == 0  # a 1-1 tie is neutral
    assert np.isnan(gv.iloc[0]["g4"])  # every check null: the group is null, not neutral
    gv2 = crypto.group_votes(checks_of(a=1, b=np.nan, c=-1, d=0, e=np.nan, f=-1, g=1, h=np.nan), groups)
    assert gv2.iloc[0]["g1"] == 0 and gv2.iloc[0]["g2"] == 0 and gv2.iloc[0]["g3"] == -1 and gv2.iloc[0]["g4"] == 1


def gv_row(*votes):
    return pd.DataFrame([list(votes)], columns=[f"g{i}" for i in range(len(votes))], dtype=float)


@pytest.mark.parametrize("votes,expect,lean,net,voting", [
    ((1, 1, 0), "bull", None, 2, 3),  # net 2: bull
    ((1, 0, 0), "mixed", "bull", 1, 3),  # net 1: mixed, leaning bull
    ((0, 0, 0), "mixed", None, 0, 3),  # net 0: mixed, no lean
    ((-1, 0, 0), "mixed", "bear", -1, 3),
    ((-1, -1, 0), "bear", None, -2, 3),  # net -2: bear
    ((1, 1, -1, -1, 1), "mixed", "bull", 1, 5),
    ((1, 1, 1, np.nan, np.nan, -1), "bull", None, 2, 4),  # null groups are not counted
    ((1, 1, np.nan), None, None, 2, 2),  # fewer than 3 groups voting: no verdict, even at net 2
    ((-1, -1, -1, np.nan), "bear", None, -3, 3),
    ((np.nan, np.nan, np.nan), None, None, 0, 0),
])
def test_verdict_and_lean_boundaries(votes, expect, lean, net, voting):
    out = crypto.verdict(gv_row(*votes), V).iloc[0]
    assert out["verdict"] == expect and out["lean"] == lean and out["net"] == net and out["groups_voting"] == voting


def test_verdict_vote_maps_the_btc_verdict():
    s = crypto.verdict_vote(pd.Series(["bull", "bear", "mixed", None], dtype=object))
    assert s.iloc[:3].tolist() == [1.0, -1.0, 0.0] and np.isnan(s.iloc[3])


# ── causality: the future never changes the past ────────────────────────────────────────────────────────────────
def history(seed=3, n=520):
    rng = np.random.default_rng(seed)
    idx = pd.date_range("2022-01-01", periods=n, freq="D", tz="UTC")
    steps = rng.normal(0.0006, 0.03, (n, 14))
    steps[:, 0] = rng.normal(0.0008, 0.02, n)
    px = pd.DataFrame(100 * np.exp(np.cumsum(steps, axis=0)), index=idx, columns=["BTCUSDT", "ETHUSDT"] + [f"X{i}" for i in range(12)])
    vol = pd.Series(rng.uniform(500, 1500, n), index=idx)
    btc = pd.DataFrame({"open": px["BTCUSDT"].shift(1).fillna(px["BTCUSDT"]), "high": px["BTCUSDT"] * 1.02,
                        "low": px["BTCUSDT"] * 0.98, "close": px["BTCUSDT"], "volume": vol})
    fund = pd.Series(rng.normal(0.0002, 0.0002, n * 3), index=pd.date_range("2022-01-01", periods=n * 3, freq="8h", tz="UTC"))
    fng = pd.Series(rng.uniform(5, 95, n), index=idx)
    return btc, fund, fng, px


def run_all(btc, fund, fng, px):
    bc = crypto.btc_checks(btc, fund, fng, t=T)
    bv = crypto.verdict(crypto.group_votes(bc, crypto.BTC_GROUPS), V)
    mem = pd.DataFrame(True, index=px.index, columns=px.columns).drop(columns="BTCUSDT").reindex(columns=px.columns, fill_value=False)
    ac = crypto.alt_checks(px, mem, px["BTCUSDT"], crypto.verdict_vote(bv["verdict"]), T, 5)
    av = crypto.verdict(crypto.group_votes(ac, crypto.ALT_GROUPS), V)
    return bc, bv, ac, av


def test_changing_future_bars_never_changes_a_past_verdict():
    btc, fund, fng, px = history()
    base = run_all(btc, fund, fng, px)
    cut = 400  # the last day that must not change; a Wednesday-ish day, mid-week and mid-swing
    day = btc.index[cut]
    rng = np.random.default_rng(99)
    btc2, px2 = btc.copy(), px.copy()
    junk = rng.uniform(0.2, 5.0, (len(btc) - cut - 1, px.shape[1]))
    px2.iloc[cut + 1:] = px.iloc[cut + 1:].to_numpy() * junk
    for col, k in (("open", 0), ("high", 0), ("low", 0), ("close", 0)):
        btc2.iloc[cut + 1:, btc2.columns.get_loc(col)] = btc.iloc[cut + 1:][col].to_numpy() * junk[:, 0]
    btc2.iloc[cut + 1:, btc2.columns.get_loc("volume")] *= 7
    fund2, fng2 = fund.copy(), fng.copy()
    fund2[fund2.index > day + pd.Timedelta(days=1)] = 0.01
    fng2[fng2.index > day] = 1.0
    changed = run_all(btc2, fund2, fng2, px2)
    for a, b in zip(base, changed, strict=True):
        if isinstance(a, dict):
            for cid in a:
                pd.testing.assert_frame_equal(a[cid].loc[:day], b[cid].loc[:day], check_exact=False, rtol=1e-9)
        else:
            pd.testing.assert_frame_equal(a.loc[:day], b.loc[:day])
    assert not changed[1].equals(base[1])  # the test is not vacuous: later days did change


@pytest.mark.parametrize("cut", [300, 305, 420])  # includes a Sunday cut and a mid-week one
def test_truncating_the_history_gives_the_same_past(cut):
    btc, fund, fng, px = history(seed=8)
    full = run_all(btc, fund, fng, px)
    day = btc.index[cut]
    part = run_all(btc.loc[:day], fund[fund.index <= day + pd.Timedelta(hours=23)], fng.loc[:day], px.loc[:day])
    for a, b in zip(full, part, strict=True):
        if isinstance(a, dict):
            for cid in a:
                pd.testing.assert_frame_equal(a[cid].loc[:day], b[cid].loc[:day], check_exact=False, rtol=1e-9)
        else:
            pd.testing.assert_frame_equal(a.loc[:day], b.loc[:day])


# ── key validation, atomic save, load, latest ───────────────────────────────────────────────────────────────────
@pytest.fixture
def store(tmp_path, monkeypatch):
    monkeypatch.setattr(crypto, "DIR", tmp_path / "briefs")
    return tmp_path


def stub(key, made_at=None, live=False, **extra):
    return {"key": key, "made_at": made_at if made_at is not None else time.time(), "live": live, "bar": "2026-01-01",
            "headline": "x", "btc": {"verdict": "bull"}, "alts": {"verdict": "bear"}, "sources": [], "errors": [], **extra}


@pytest.mark.parametrize("bad", ["../x", "..", "2026-11-29/../../x", "2026-11-29.json", "2026-11-29T12", "2026-1-29",
                                 "", "x", "2026-11-29T1234\n", "/etc/passwd", "2026-11-29T123456", None, 5])
def test_bad_keys_never_touch_the_disk(store, bad):
    assert crypto.load(bad) is None
    with pytest.raises(ValueError):
        crypto._path(bad)
    with pytest.raises(ValueError):
        crypto.save(stub(bad))
    assert not (store / "briefs").exists() or not any((store / "briefs").iterdir())


@pytest.mark.parametrize("good", ["2026-11-29", "2026-11-29T0805"])
def test_good_keys_round_trip(store, good):
    crypto.save(stub(good))
    assert crypto.load(good)["key"] == good


def test_save_is_atomic_and_strict_json(store):
    crypto.save(stub("2026-11-29", headline="old"))
    with pytest.raises(TypeError):
        crypto.save(stub("2026-11-29", headline="new", bad={1, 2}))  # not JSON: the save must fail whole
    assert crypto.load("2026-11-29")["headline"] == "old"  # the old file is intact
    assert [p.name for p in (store / "briefs").iterdir()] == ["2026-11-29.json"]  # no temp file left behind
    crypto.save(stub("2026-11-30", nan=float("nan"), inf=float("inf")))
    raw = (store / "briefs" / "2026-11-30.json").read_text()
    assert "NaN" not in raw and "Infinity" not in raw and json.loads(raw)["nan"] is None


def test_latest_keys_and_max_age(store):
    assert crypto.latest() is None and crypto.keys() == []
    now = time.time()
    crypto.save(stub("2026-11-27", made_at=now - 3 * 86400))
    crypto.save(stub("2026-11-28T0900", made_at=now - 3600, live=True))
    crypto.save(stub("2026-11-28", made_at=now - 2 * 86400))
    ks = crypto.keys()
    assert [k["key"] for k in ks] == ["2026-11-28T0900", "2026-11-28", "2026-11-27"] and ks[0]["live"] is True
    assert crypto.latest()["key"] == "2026-11-28T0900"  # newest by made_at, not by name
    assert crypto.latest(max_age_h=2)["key"] == "2026-11-28T0900"
    assert crypto.latest(max_age_h=0.5) is None  # too old
    (store / "briefs" / "junk.json").write_text("{not json")
    assert len(crypto.keys()) == 3  # a broken file is skipped


def test_since_counts_an_unbroken_run_of_daily_briefs(store):
    day = pd.Timestamp("2026-11-29", tz="UTC")
    assert crypto._since("btc", "bull", day) is None  # yesterday has no saved brief
    for k, v in (("2026-11-25", "bear"), ("2026-11-26", "bull"), ("2026-11-27", "bull"), ("2026-11-28", "bull")):
        crypto.save({**stub(k), "btc": {"verdict": v}})
    assert crypto._since("btc", "bull", day) == "2026-11-26"
    assert crypto._since("btc", "bear", day) == "2026-11-29"  # yesterday differed: the verdict began today
    assert crypto._since("btc", None, day) is None
    crypto.save({**stub("2026-11-28T0900", live=True), "btc": {"verdict": "bull"}})  # on-request briefs do not count


# ── live vs daily, errors ───────────────────────────────────────────────────────────────────────────────────────
NOW = datetime(2026, 11, 29, 12, 0, tzinfo=UTC).timestamp()  # 20:00 Kuala Lumpur


@pytest.fixture
def fake(store, monkeypatch):
    """Synthetic sources: Bitcoin rising to a closed 2026-11-28 bar, then a running 2026-11-29 candle that crashes."""
    idx = pd.date_range("2024-06-01", "2026-11-29", freq="D", tz="UTC")
    n = len(idx)

    def bars(sym, start, tf="1d"):
        if tf == "1h":  # today's hours, each closing at its own price; the one that has not closed yet must not be read
            last = bars(sym, "2026-11-28")["close"].iloc[-1]
            hrs = pd.date_range(start, periods=13, freq="h", tz="UTC")
            c = pd.Series([last] * 12 + [last * 99], index=hrs)
            return pd.DataFrame({"open": c, "high": c * 1.01, "low": c * 0.99, "close": c, "volume": 10.0}, index=hrs)
        rng = np.random.default_rng(zlib.crc32(sym.encode()))  # the same bars every call
        base = 100 * np.exp(np.cumsum(rng.normal(0.001, 0.02, n))) if "BTC" in sym else 50 * np.exp(np.cumsum(rng.normal(0.001, 0.03, n)))
        c = pd.Series(base, index=idx)
        if sym == "BINANCE:BTCUSDT":
            c.iloc[-1] = c.iloc[-2] * 0.5  # the running candle
        df = pd.DataFrame({"open": c.shift(1).fillna(c), "high": c * 1.01, "low": c * 0.99, "close": c, "volume": 1000.0}, index=idx)
        return df[df.index >= pd.Timestamp(start, tz="UTC")]

    monkeypatch.setattr(crypto, "_bars", bars)
    monkeypatch.setattr(crypto.crypto_hourly, "forecast", lambda now: {"as_of": now, "sides": {}, "errors": ["a forecast note"]})
    monkeypatch.setattr(crypto.crypto_daily, "forecast", lambda now: {"as_of": now, "sides": {}, "errors": ["a daily note"]})
    monkeypatch.setattr(crypto, "_fetch_funding", lambda days: pd.Series(0.0001, index=pd.date_range("2026-10-01", periods=200, freq="8h", tz="UTC")))
    monkeypatch.setattr(crypto, "fng_series", lambda limit: pd.Series([30.0] * 6, index=pd.date_range("2026-11-24", periods=6, freq="D", tz="UTC")))
    from edgewise.data import crypto_universe
    monkeypatch.setattr(crypto_universe, "top", lambda n: [{"symbol": f"BINANCE:{b}USDT", "base": b, "quote_volume_24h": 1.0}
                                                           for b in ["BTC", "ETH"] + [f"C{i}" for i in range(20)]][:n])
    return bars


def test_daily_brief_ignores_the_running_candle_and_live_includes_it(fake):
    daily = crypto.build(live=False, now=NOW)
    live = crypto.build(live=True, now=NOW)
    assert daily["live"] is False and live["live"] is True
    assert daily["key"] == "2026-11-29" and daily["bar"] == "2026-11-28"
    assert re.fullmatch(r"2026-11-29T2000", live["key"])  # Kuala Lumpur time
    assert live["bar"] == "2026-11-28"  # the last CLOSED day read
    assert live["btc"]["price"] < daily["btc"]["price"] * 0.6  # the running candle is half the previous close
    assert crypto.load("2026-11-29")["live"] is False and crypto.load("2026-11-29T2000")["live"] is True
    # weekly, structure and volume read closed bars only, so the running candle cannot move them
    for cid in ("weekly", "structure", "volume"):
        d = {c["id"]: c for g in daily["btc"]["groups"] for c in g["checks"]}[cid]
        lv = {c["id"]: c for g in live["btc"]["groups"] for c in g["checks"]}[cid]
        assert d["vote"] == lv["vote"] and d["value"] == lv["value"], cid
    # ... while the price checks see it: the crash drops the live price below its 200-day average
    assert {c["id"]: c for g in live["btc"]["groups"] for c in g["checks"]}["momentum"]["vote"] == "bear"


def test_hourly_brief_stops_at_the_last_1h_close(fake):
    late = crypto.build(live=True, now=NOW + 47 * 60)  # 12:47 UTC: the 12:00 candle is still open (its fake price is 99 times higher)
    on_time = crypto.build(live=True, now=NOW + 60)
    assert late["key"] == on_time["key"] == "2026-11-29T2000" and late["as_of"] == NOW
    assert late["btc"]["price"] == on_time["btc"]["price"] and late["alts"]["change_30d_pct"] == on_time["alts"]["change_30d_pct"]
    assert late["forecast"]["as_of"] == NOW + 47 * 60 and "a forecast note" in late["errors"]
    assert late["forecast_daily"]["as_of"] == NOW + 47 * 60 and "a daily note" in late["errors"]


def test_a_missing_hour_fails_and_the_first_hour_of_the_day_uses_closed_days(fake):
    with pytest.raises(RuntimeError, match="not there yet"):
        crypto.build(live=True, now=NOW + 2 * 3600)  # only 13 hours exist, so the hour to 14:00 is missing
    midnight = datetime(2026, 11, 29, 0, 1, tzinfo=UTC).timestamp()
    hourly, daily = crypto.build(live=True, now=midnight), crypto.build(live=False, now=midnight)
    assert hourly["btc"]["price"] == daily["btc"]["price"] and hourly["key"] == "2026-11-29T0800"
    assert crypto.latest()["key"] == hourly["key"]  # the same close, but the hourly one has the forecast
    assert crypto.latest(closed=True)["key"] == daily["key"]


def test_a_failing_forecast_leaves_the_brief(fake, monkeypatch):
    def boom(now):
        raise RuntimeError("no model")
    monkeypatch.setattr(crypto.crypto_hourly, "forecast", boom)
    monkeypatch.setattr(crypto.crypto_daily, "forecast", boom)
    b = crypto.build(live=True, now=NOW)
    assert b["forecast"] is None and "hourly forecast: no model" in b["errors"] and b["btc"]["verdict"] is not None
    assert b["forecast_daily"] is None and "daily forecast: no model" in b["errors"]


def test_brief_matches_the_contract_and_is_strict_json(fake):
    b = crypto.build(live=False, now=NOW)
    json.dumps(b, allow_nan=False)
    assert set(b) == {"key", "made_at", "as_of", "forecast", "forecast_daily", "bar", "live", "headline", "btc", "alts", "sources", "errors"}
    assert b["forecast"] is None and b["forecast_daily"] is None  # the daily record has none
    for s in (b["btc"], b["alts"]):
        assert set(s) == {"verdict", "lean", "net", "groups_voting", "price", "change_30d_pct", "groups", "against", "flips", "since", "evidence"}
        assert s["verdict"] in ("bull", "bear", "mixed", None)
        for g in s["groups"]:
            assert g["vote"] in ("bull", "bear", "neutral", None)
            for c in g["checks"]:
                assert set(c) == {"id", "label", "vote", "value", "why"} and c["vote"] in ("bull", "bear", "neutral", None)
    assert b["alts"]["price"] is None and b["btc"]["price"] > 0
    assert b["headline"].startswith("Bitcoin is ") and b["headline"].endswith(".")
    assert [g["id"] for g in b["btc"]["groups"]] == ["trend", "structure", "momentum", "volume", "positioning", "sentiment"]
    assert [g["id"] for g in b["alts"]["groups"]] == ["trend", "breadth", "momentum", "versus", "bitcoin"]


def test_a_failing_source_nulls_its_checks_and_the_rest_builds(fake, monkeypatch):
    def boom(*a, **k):
        raise RuntimeError("source down")
    monkeypatch.setattr(crypto, "_fetch_funding", boom)
    monkeypatch.setattr(crypto, "fng_series", boom)
    b = crypto.build(live=False, now=NOW)
    ck = {c["id"]: c for g in b["btc"]["groups"] for c in g["checks"]}
    assert ck["funding"]["vote"] is None and ck["fng"]["vote"] is None and "source down" in ck["funding"]["why"]
    assert any("funding" in e for e in b["errors"]) and any("fear" in e for e in b["errors"])
    assert b["btc"]["groups_voting"] == 4 and b["btc"]["verdict"] is not None  # four groups still vote
    assert b["alts"]["verdict"] is not None


def test_alts_failure_leaves_a_btc_brief(fake, monkeypatch):
    from edgewise.data import crypto_universe

    def boom(n):
        raise RuntimeError("no universe")
    monkeypatch.setattr(crypto_universe, "top", boom)
    b = crypto.build(live=False, now=NOW)
    assert b["alts"]["verdict"] is None and b["alts"]["groups"] == [] and b["btc"]["verdict"] is not None
    assert any(e.startswith("alts:") for e in b["errors"])
    assert b["headline"] == f"Bitcoin is {crypto._word(b['btc']['verdict'], b['btc']['lean'])} and alts are not readable (not enough data)."


def test_no_bitcoin_bars_raises_so_the_scheduler_retries(fake, monkeypatch):
    monkeypatch.setattr(crypto, "_bars", lambda sym, start, tf="1d": pd.DataFrame({c: [] for c in ("open", "high", "low", "close", "volume")}, index=pd.DatetimeIndex([], tz="UTC")))
    with pytest.raises(RuntimeError):
        crypto.build(live=False, now=NOW)


# ── scheduler ───────────────────────────────────────────────────────────────────────────────────────────────────
def at(h, m, day=29):
    return datetime(2026, 11, day, h, m, tzinfo=UTC).timestamp()


def saving(calls):
    def fake_build(live=False, now=None):
        calls.append((live, now))
        crypto.save(stub(crypto.hour_key(now) if live else crypto.daily_key(now), made_at=now, live=live))
        return {}
    return fake_build


def test_scheduler_makes_the_hourly_brief_every_hour_and_the_daily_record_once(store, monkeypatch):
    calls = []
    monkeypatch.setattr(crypto, "build", saving(calls))
    assert crypto.tick(at(0, 0)) == "idle"  # the hour has not had its minute
    assert crypto.tick(at(0, 1)) == "built" and calls == [(True, at(0, 1))]  # the daily candle has not had its five minutes
    assert crypto.tick(at(0, 5)) == "built" and calls[1:] == [(False, at(0, 5))]
    assert crypto.tick(at(0, 59)) == "idle" and crypto.tick(at(1, 0)) == "idle"
    assert crypto.tick(at(1, 1)) == "built" and calls[2:] == [(True, at(1, 1))]
    assert crypto.tick(at(9, 30)) == "built" and len(calls) == 4  # app opened mid-hour: that hour's brief only
    assert crypto.tick(at(9, 0, day=30)) == "built" and calls[4:] == [(False, at(9, 0, day=30))]
    assert crypto.due(at(9, 0, day=30)) is False


def test_old_hourly_briefs_are_dropped_and_the_rest_kept(store):
    now = at(12, 1)
    for key, hours, live in (("2026-11-20T0800", 220, True), ("2026-11-29T1900", 1, True), ("2026-11-20T0423", 220, True), ("2026-11-20", 220, False)):
        crypto.save(stub(key, made_at=now - hours * 3600, live=live))
    crypto._prune(now)
    assert {k["key"] for k in crypto.keys()} == {"2026-11-29T1900", "2026-11-20T0423", "2026-11-20"}  # noqa: SIM118 - crypto is the module, keys() its function


def test_scheduler_failure_returns_failed_and_tries_again(store, monkeypatch):
    n = {"calls": 0}

    calls = []
    good = saving(calls)

    def flaky(live=False, now=None):
        n["calls"] += 1
        if n["calls"] == 1:
            raise RuntimeError("Binance down")
        return good(live, now)
    monkeypatch.setattr(crypto, "build", flaky)
    assert crypto.tick(at(1, 1)) == "failed" and crypto.due(at(1, 20))
    assert calls == [(True, at(1, 1))]  # the daily one failed, and the hourly one was still made
    assert crypto.tick(at(1, 20)) == "built" and not crypto.due(at(1, 40))


def test_start_is_off_with_the_env_switch(monkeypatch):
    monkeypatch.setenv("EDGEWISE_NO_SCHEDULER", "1")
    monkeypatch.setattr(crypto, "_started", False)
    crypto.start()
    assert crypto._started is False


# ── the API ──────────────────────────────────────────────────
def test_the_api_reads_saved_briefs_and_reports_a_failed_build(monkeypatch, tmp_path):
    from fastapi.testclient import TestClient

    from edgewise.api.app import app

    monkeypatch.setattr(crypto, "DIR", tmp_path / "api")
    c = TestClient(app)
    assert c.get("/api/crypto-brief").json() == {"brief": None, "keys": []}
    crypto.save({"key": "2026-11-29", "made_at": 1.0, "live": False})
    assert c.get("/api/crypto-brief").json()["brief"]["key"] == "2026-11-29"
    assert c.get("/api/crypto-brief?key=2026-11-29").json()["keys"] == [{"key": "2026-11-29", "made_at": 1.0, "live": False}]
    for bad in ("2026-11-28", "../../secrets", "2026-11-29.json"):
        assert c.get("/api/crypto-brief", params={"key": bad}).status_code == 404

    asked = []

    def build(live=False):
        asked.append(live)
        raise RuntimeError("no network")

    monkeypatch.setattr(crypto, "build", build)
    r = c.post("/api/crypto-brief")
    assert (r.status_code, asked) == (502, [True]) and "no network" in r.json()["detail"]
    assert c.post("/api/crypto-brief", headers={"origin": "https://evil.example"}).status_code == 403 and asked == [True]
