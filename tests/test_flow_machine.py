"""Crypto Flow Machine on paper (forwardtest/flow_machine.py) against the round 19 lab's own weights on 45 real coins."""
import json
import urllib.error

import numpy as np
import pandas as pd
import pytest

from edgewise.forwardtest import bot
from edgewise.forwardtest import flow_book as fb
from edgewise.forwardtest import flow_machine as m
from edgewise.forwardtest import flow_v2 as f

FIXTURE = bot.ROOT / "tests/fixtures/round19/flow_machine.npz"  # made by scripts/research/round19/wire_flow_machine.py fixture
T0 = 1_797_897_600.0 + 300  # 2026-12-22 00:05 UTC
HOUR = 3_600_000


def test_weights_are_the_labs():
    z = np.load(FIXTURE)
    coins, end = list(z["coins"]), pd.Timestamp(str(z["last"]), tz="UTC")
    frame = lambda x: pd.DataFrame(x, pd.date_range(end=end, periods=len(x), freq="D"), coins)
    skip = {"coins", "last", "signs", "want", "u", "rank"}
    R = {k: frame(z[k].astype(float)) for k in z.files if k not in skip}
    R = {k: v.reindex(R["close"].index) for k, v in R.items()}
    signs = json.loads(str(z["signs"]))
    assert signs == m.pick(2026)["facts"]
    w, want = m.book(m.facts(R), signs, frame(z["u"]), frame(z["rank"].astype(float)), R["close"]), frame(z["want"])
    assert want.abs().sum(axis=1).min() > 0.8
    np.testing.assert_allclose(w.tail(3), want, atol=1e-7)


def test_a_year_without_a_pick_stops():
    with pytest.raises(RuntimeError, match="pick 2031"):
        m.pick(2031)


def test_every_saved_pick_has_a_live_source():
    for year, p in json.loads(m.PICKS.read_text(encoding="utf-8")).items():
        assert p["layer"] in ("none", "trend", "vt", "trend+vt") and set(p["facts"].values()) <= {1, -1}, year
        assert p["data_to"] < f"{year}-01-01" and "age" not in p["facts"], year


class Exchange:
    """Binance as the module sees it: 24 coins with made-up prices, every endpoint the two flow books read."""

    coins = ("BTCUSDT", "ETHUSDT", "1000XUSDT", *(f"C{i}USDT" for i in range(21)))
    late = False

    def value(self, sym, t, salt):
        return (np.sin(self.coins.index(sym) * 12.9898 + t // HOUR * 78.233 + salt * 37.719) * 43_758.5453) % 1  # cheap noise

    def candle(self, sym, t, step):
        i, p = self.coins.index(sym), 100 * (1 + 0.1 * np.sin(t / (HOUR * 200) + self.coins.index(sym)))
        q = (1e8 if step == HOUR else 2.4e9) / (i + 1)
        return [t, p, p * 1.01, p * 0.99, p * (1 + 0.004 * (self.value(sym, t, 1) - 0.5)), 1, t + step - 1, q, 9, 1,
                q * (0.45 + 0.1 * self.value(sym, t, 2)), 0]

    def __call__(self, url, **k):
        path, now = url.split("/")[-1], int(T0 * 1000)
        if path == "price":
            return [{"symbol": s.replace("1000", "") if "/api/" in url else s, "price": "100"} for s in self.coins]
        if path == "fundingRate" and "symbol" not in k:
            a = k["startTime"] // (8 * HOUR) * 8 * HOUR + 8 * HOUR
            return [{"symbol": s, "fundingTime": t, "fundingRate": 1e-4 * self.value(s, t, 3)} for t in range(a, k["endTime"], 8 * HOUR) for s in self.coins]
        if path == "fundingRate":
            return []
        sym = next(s for s in self.coins if k["symbol"] in (s, s.replace("1000", "")))
        if "klines" in path.lower():
            step = HOUR if k["interval"] == "1h" else 24 * HOUR
            a = k.get("startTime", (now // step - k["limit"] + 1) * step)
            b = min(k.get("endTime", now), now) - (HOUR if self.late and step == HOUR else 0)
            return [self.candle(sym, t, step) for t in range(a, b + 1, step)][:k["limit"]]
        return [{"timestamp": t, "longShortRatio": 1 + self.value(sym, t, 4), "sumOpenInterest": 1e6 * (1 + self.value(sym, t, 5)),
                 "sumOpenInterestValue": 1e8} for t in range(k["startTime"], k["endTime"], HOUR // 12)][::12] + [
                {"timestamp": k["endTime"] - 299_999, "longShortRatio": 1.5, "sumOpenInterest": 1e6, "sumOpenInterestValue": 1e8}]


@pytest.mark.parametrize("layer", ["trend", "trend+vt"])
def test_the_real_tick_trades_once_a_day_and_a_late_feed_changes_nothing(tmp_path, monkeypatch, layer):
    ex, day = Exchange(), pd.Timestamp("2026-12-22", tz="UTC")
    for mod in (fb, f, m):
        monkeypatch.setattr(mod, "_get", ex)
    monkeypatch.setattr(fb, "coins", lambda: list(ex.coins))

    def no_archive(url, **k):
        raise urllib.error.HTTPError(url, 404, "", None, None)

    monkeypatch.setattr(f.urllib.request, "urlopen", no_archive)
    monkeypatch.setattr(bot, "DIR", tmp_path / "ledger")
    monkeypatch.setattr(f, "CACHE", tmp_path / "v2")
    monkeypatch.setattr(m, "CACHE", tmp_path / "machine")
    monkeypatch.setattr(m, "PICKS", tmp_path / "picks.json")
    monkeypatch.setattr(f, "_PANEL", {})
    monkeypatch.setattr(bot, "settings", lambda *a: {"running": True})
    monkeypatch.setattr(bot, "lid_closed", lambda: False)
    facts = {"tk7": 1, "sp7": 1, "fu3": -1, "ttp7": -1, "absorb7": 1}
    m.PICKS.write_text(json.dumps({"2026": {"facts": facts, "layer": layer}}), encoding="utf-8")

    ex.late = True
    m.tick(T0)
    L = bot._read(m.FILE, {})
    assert "hourly.parquet" in L["error"] and not L["positions"] and not L["days"]
    ex.late = False
    m.tick(T0 + fb.RETRY)
    m.tick(T0 + 2 * fb.RETRY)
    L = bot._read(m.FILE, {})
    assert L["error"] is None and len(L["days"]) == 1 and len(L["positions"]) >= 15
    assert L["days"][0]["gross"] == pytest.approx(sum(abs(p["weight"]) for p in L["positions"].values()), abs=1e-3)
    if layer == "trend":                                                       # no band: exactly the target
        want = m.target(T0 + fb.RETRY)
        assert all(L["positions"][s]["weight"] == pytest.approx(w, abs=1e-4) for s, w in want.items())
    h = pd.read_parquet(m.CACHE / "hourly.parquet")
    assert h["day"].max() == day - f.DAY and not h.duplicated(["sym", "day"]).any()
    s = m.status()
    assert s["state"] == "running" and s["tier"] == "WIN" and s["venue"] == "crypto" and s["rule"] == m.RULE

    m.tick(T0 + 11 * 86_400)                                                   # 2027 has no pick here: nothing trades
    assert "pick 2027" in bot._read(m.FILE, {})["error"] and len(bot._read(m.FILE, {})["days"]) == 1


def test_a_days_hours_become_the_labs_sums():
    i = pd.date_range("2026-12-20 23:00", periods=25, freq="h", tz="UTC")
    k = pd.DataFrame({"close": 100.0, "qv": 1e6, "buy": 6e5}, i)
    k.loc[i[3], "close"] = 110.0                                               # up in hour 2, back down in hour 3
    k.loc[i[5], ["qv", "buy"]] = 0.0                                           # an hour without a trade has no side
    d = m.by_day(k, pd.Series(0.001, i[1:])).iloc[-1]
    up = np.log(1.1)
    assert d["hqv"] == 23e6 and d["sf"] == pytest.approx(23 * 2e5) and d["nbuy"] == 23 and d["prem"] == pytest.approx(0.001)
    assert d["sf_dn"] == pytest.approx(2e5) and d["sf_up"] == pytest.approx(22 * 2e5)
    assert d["r2"] == pytest.approx(2 * up**2) and d["r2dn"] == pytest.approx(up**2) and d["s_asia"] == pytest.approx(0, abs=1e-6)
    assert d["qv_us"] == 8e6 and d["qv_asia"] == 7e6
