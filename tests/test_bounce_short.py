"""Failed-bounce short on paper (forwardtest/bounce_short.py) against the reviewer's engine in round19/review_rescue_crypto."""
import copy
import json
import shutil

import numpy as np
import pandas as pd
import pytest

from edgewise.forwardtest import bot
from edgewise.forwardtest import bounce_short as bs
from edgewise.screener import crypto

HOUR = 3600.0
B0 = 1_797_897_600 // 3600 // 4 * 4  # 2026-12-22 00:00 UTC, in hours
T0 = B0 * HOUR + 180
FIX = dict(np.load(bot.ROOT / "tests/fixtures/round19/bounce_short.npz"))
WANT = json.loads(str(FIX["want"]))


def test_the_reviewers_signals_and_trades_come_out_again():
    """20 days of 2025 on real bars, started flat: the same coins in the same order, the same exits and the same money."""
    h0 = int(FIX["hour0"])
    day0 = pd.Timestamp(h0 * HOUR, unit="s", tz="UTC")
    qv = pd.DataFrame(FIX["qv"], pd.date_range(day0 - pd.Timedelta(days=30), periods=len(FIX["qv"]), freq="D"), FIX["qv_names"])
    rank = bs.ranks(qv)
    close = pd.DataFrame(FIX["close"], FIX["close_hour"], FIX["names"])
    closes = {s: close[s].loc[close[s].first_valid_index():] for s in close if close[s].notna().any()}
    names, px, fund = list(FIX["traded"]), FIX["opens"].astype(float), FIX["fund"].astype(float)
    L, got = copy.deepcopy(bs.BLANK), {}
    for i in range(len(px)):
        hour, now = h0 + i, (h0 + i) * HOUR
        found = bs.signals(closes, rank, hour) if hour % 4 == 0 else []
        if found:
            got[str(hour)] = [s for s, _ in found]
        p = {s: v for s, v in zip(names, px[i], strict=True) if np.isfinite(v)}
        stamps = {s: [{"fundingTime": now * 1000, "fundingRate": v}] for s, v in zip(names, fund[i], strict=True)}
        bs.look(L, hour, p, {s: {hour: v} for s, v in p.items()}, stamps, set(), now)
        L["last"] = now
        bs.enter(L, hour, hour, found, p, now)
    assert got == WANT["signals"]
    trades = [[t["symbol"][8:-2], round(t["opened"] / HOUR), round(t["closed"] / HOUR), t["why"]] for t in L["trades"]]
    assert sorted(trades) == sorted(w[:4] for w in WANT["trades"]) and {"stop", "time"} == {t[3] for t in trades}
    result = {(t["symbol"][8:-2], round(t["opened"] / HOUR)): t["pnl_pct"] / 100 for t in L["trades"]}
    for sym, opened, _, _, ret in WANT["trades"]:
        assert result[sym, opened] == pytest.approx(ret, abs=2e-5)
    assert L["equity"] / 100_000 == pytest.approx(WANT["equity"], rel=1e-5)
    assert sum(L["coins"].values()) == pytest.approx(L["equity"] - 100_000)


def test_the_coins_not_asked_for_never_belong_in_the_top_40(tmp_path, monkeypatch):
    """Day by day on real volumes: the same first 40 as when every coin is read every day, for a fraction of the requests."""
    full = pd.DataFrame(FIX["qv"], pd.date_range("2025-01-01", periods=len(FIX["qv"]), tz="UTC"), FIX["qv_names"])
    asked = []

    def klines(sym, limit):
        asked.append(sym)
        x = full[sym].dropna()
        return [[int(t.timestamp() * 1000), 0, 0, 0, 0, 0, 0, str(v)] for t, v in x[x.index <= world["today"]].tail(limit).items()]

    world = {}
    monkeypatch.setattr(bs, "CACHE", tmp_path)
    monkeypatch.setattr(bs.fb, "coins", lambda: list(full.columns[full.loc[:world["today"]].iloc[-2].notna()]))
    monkeypatch.setattr(bs.fb, "_klines", klines)
    counts = []
    for today in full.index[31:]:
        world["today"] = today
        asked.clear()
        got = bs.ranks(bs.volumes(today)).iloc[-1]
        want = bs.ranks(full[full.index < today]).iloc[-1]
        assert got[got <= bs.TOP].sort_values().to_dict() == want[want <= bs.TOP].sort_values().to_dict()
        counts.append(len(asked))
    assert sum(counts[1:]) < 0.25 * counts[0] * len(counts[1:])


def weak_close(bar: int) -> float:
    """4-hour closes of WEAKUSDT: a long slide, an eight-bar bounce, and a red bar that closes at B0. It slides on after that."""
    k = (bar - (B0 - 4)) // 4
    return 100 - 0.1 * k if k >= 0 else 101 + 0.8 * (8 + k) if k >= -8 else 101 - 0.2 * (k + 8)


@pytest.fixture
def paper(tmp_path, monkeypatch):
    """The real tick() on a made-up Binance: WEAKUSDT gives one signal at B0, the other coins stand still."""
    world = {"weak": 100.0, "open": {}, "rate": 0.0, "asked": [], "coins": [bs.BTC, "WEAKUSDT", *(f"C{i}USDT" for i in range(43))]}

    def get(url, **q):
        path, ms = url.rsplit("/", 1)[1], 3_600_000
        world["asked"].append(path)
        if path == "exchangeInfo":
            return {"symbols": [{"symbol": s, "contractType": "PERPETUAL", "quoteAsset": "USDT", "status": "TRADING"}
                                for s in world["coins"]]}
        if path == "price":
            return [{"symbol": s, "price": str(world["weak"] if s == "WEAKUSDT" else 100.0)} for s in world["coins"]]
        if path == "fundingRate":
            first = -(-q["startTime"] // (8 * ms)) * 8 * ms
            return [{"symbol": s, "fundingTime": t, "fundingRate": str(rate), "markPrice": "100"}
                    for t in range(first, q["endTime"] + 1, 8 * ms) for s, rate in ((bs.BTC, 0.001), ("WEAKUSDT", world["rate"]))]
        step, weak = {"1h": 1, "4h": 4, "1d": 24}[q["interval"]], q["symbol"] == "WEAKUSDT"
        last = int(world["now"] // 3600) // step * step
        start = q["startTime"] // ms if "startTime" in q else last - step * (q["limit"] - 1)
        close = lambda h: weak_close(h) if weak and step == 4 else 100.0
        return [[h * ms, str(world["open"].get(h, 100.0) if weak else 100.0), "0", "0", str(close(h)), "1", 0, "5e7" if weak else "1e7"]
                for h in range(start, last + 1, step)][:q["limit"]]

    monkeypatch.setattr(bot, "DIR", tmp_path)
    monkeypatch.setattr(bot, "settings", lambda *a: {"running": True})
    monkeypatch.setattr(bot, "lid_closed", lambda: False)
    monkeypatch.setattr(bs, "CACHE", tmp_path / "cache")
    for m in (bs, bs.fb, crypto):
        monkeypatch.setattr(m, "_get", get)

    def go(now):
        world["now"] = now
        world["asked"].clear()
        bs.tick(now)
        return bot._read(bs.FILE, {})
    world["go"] = go
    return world


def test_a_signal_is_shorted_against_btc_and_held_two_weeks(paper):
    L = paper["go"](T0)
    assert L["error"] is None and [p["sym"] for p in L["shorts"]] == ["WEAKUSDT"] and L["missed"] == 0
    p = L["shorts"][0]
    assert p["qty"] * 100 == pytest.approx(2_500) == p["btc_qty"] * 100 and p["late_h"] == 0.05
    assert L["equity"] == pytest.approx(100_000 - 2_500 * (0.0015 + 0.0007))
    paper["go"](T0 + 60)
    assert paper["asked"] == []                                                # nothing is due inside the hour
    paper["rate"] = 0.002
    L = paper["go"](T0 + 8 * HOUR)                                             # the short earns 0.2%, the BTC long pays 0.1%
    assert L["shorts"][0]["funding"] == pytest.approx(2_500 * (0.002 - 0.001)) and L["missed"] == 0
    assert "exchangeInfo" not in paper["asked"] and len(paper["asked"]) < 60  # the day's volumes come from the disk
    L = paper["go"](T0 + 335 * HOUR)
    assert len(L["shorts"]) == 1
    L = paper["go"](T0 + 336 * HOUR)
    assert L["shorts"] == [] and L["trades"][0]["why"] == "time"
    assert sum(d["price"] + d["funding"] - d["cost"] for d in L["days"]) == pytest.approx(L["equity"] - 100_000, abs=0.05)
    s = bs.status()
    assert (s["tier"], s["venue"], s["closed"], s["state"]) == ("MOONSHOT", "crypto", 1, "running")


def test_a_stop_waits_for_the_next_hour_but_not_after_a_sleep(paper):
    paper["go"](T0)
    paper["weak"], paper["open"] = 151.0, {B0 + 1: 151.0, B0 + 2: 151.0}
    assert len(paper["go"](T0 + HOUR)["shorts"]) == 1
    paper["weak"] = 140.0
    L = paper["go"](T0 + 2 * HOUR)
    assert L["trades"][0]["why"] == "stop" and L["trades"][0]["exit"] == 140.0
    bot._write(bs.FILE, {})
    paper["weak"], paper["open"] = 100.0, {B0 + 3: 150.0}                       # over the stop for one hour of the night only
    paper["go"](T0)
    assert paper["go"](T0 + 7 * HOUR)["trades"][0]["exit"] == 100.0


def test_a_signal_older_than_the_last_4_hour_close_is_missed(paper):
    paper["go"](T0 - 4 * HOUR)
    L = paper["go"](T0 + 9 * HOUR)
    assert L["shorts"] == [] and L["missed"] == 1
    bot._write(bs.FILE, {})
    shutil.rmtree(bs.CACHE)
    L = paper["go"](T0 + 3.5 * HOUR)                                            # the same signal, still inside its 4 hours
    assert L["shorts"][0]["late_h"] == 3.55


def test_a_failed_read_changes_nothing_and_the_halt_closes_everything(paper, monkeypatch):
    before = paper["go"](T0)
    ok = bs.opens
    monkeypatch.setattr(bs, "opens", lambda *a: {})
    L = paper["go"](T0 + HOUR)
    assert "WEAKUSDT" in L["error"] and L | {"error": None, "next_try": 0.0} == before
    monkeypatch.setattr(bs, "opens", ok)
    bot._write(bs.FILE, L | {"peak": 160_000.0, "next_try": 0.0})
    L = paper["go"](T0 + HOUR)
    assert L["killed"] and L["shorts"] == [] and L["trades"][0]["why"] == "stop rule" and bs.status()["state"] == "killed"
