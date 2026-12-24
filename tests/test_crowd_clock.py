"""Crowd Clock holds what the reviewer's rebuild held, needs a pick for the year, and waits for ProShares' row."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from lemma.forwardtest import bot
from lemma.forwardtest import crowd_clock as cc
from lemma.forwardtest import stock_book as sb

NY = sb.VENUE["us"]["tz"]


@pytest.fixture(scope="module")
def lab():
    """The crowd's flow computed from ProShares' file, and the reviewer's QQQ and SPY exposure by the day it was held."""
    with np.load(Path(__file__).parent / "fixtures/round21/crowd_clock.npz") as z:
        days = pd.DatetimeIndex(z["days"].astype("datetime64[D]")).as_unit("ns")
        return pd.DataFrame(z["flows"], days, ["index", "ndx", "spx"]), pd.DataFrame(z["held"].astype(float), days, ["QQQ", "SPY"])


def test_holds_what_the_reviewer_held_all_of_2026(lab):
    flow, held = lab
    ours = cc.exposure(flow, cc.picks(2026)).shift(1).loc["2026"]  # the count of a day is held from the next open
    assert len(ours) == 244 and held.loc["2026"].sum(axis=1).max() > 1.6
    pd.testing.assert_frame_equal(ours, held.loc["2026"], check_exact=False, atol=1e-6, rtol=0, check_freq=False)
    cut = cc.exposure(flow.loc[:"2026-04-08"], cc.picks(2026)).iloc[-1]  # later days change nothing
    pd.testing.assert_series_equal(cut, cc.exposure(flow, cc.picks(2026)).loc["2026-04-08"], check_exact=False, atol=1e-9)


def test_picks_and_weights():
    for year in (2026, 2027):
        assert len(cc.picks(year)) == 115 and {v[1] for v in cc.picks(year)} <= set(cc.GROUPS)
    with pytest.raises(RuntimeError, match="no versions picked for 2028"):
        cc.picks(2028)
    assert cc.weights(0.3, 0.1) == pytest.approx({"QQQ": 0.3, "SPY": 0.1, "TQQQ": 0, "UPRO": 0, "BIL": 0.6})
    w = cc.weights(1.2, 0.4)
    assert sum(w.values()) == pytest.approx(1) and min(w.values()) >= 0
    assert w["QQQ"] + 3 * w["TQQQ"] == pytest.approx(1.2) and w["SPY"] + 3 * w["UPRO"] == pytest.approx(0.4)
    assert cc.weights(0, 0)["BIL"] == 1


def test_flow_is_new_money_not_price():
    """Every fund moves with its price and only SQQQ, a bet against the Nasdaq, gets new money: the crowd turned bearish."""
    nav = pd.DataFrame({s: [10.0, 11.0] for s in cc.ALL})
    aum = nav * 100
    aum.loc[1, "SQQQ"] += 50
    got = cc.flows(nav, aum).iloc[1]
    assert got["spx"] == 0 and got["ndx"] == pytest.approx(-150 / (1000 * 11)) and got["ndx"] < got["index"] < 0


def test_tick_waits_for_the_row_then_orders_and_fills(monkeypatch, tmp_path):
    days = pd.bdate_range("2023-03-01", "2026-01-02").drop("2026-01-01").as_unit("ns")
    rng = np.random.default_rng(3)
    files = {s: pd.DataFrame({"day": days, "fund": s, "nav": 10.0, "aum": 1e9 * np.exp(rng.normal(0, 0.02, len(days)).cumsum())}) for s in cc.ALL}
    bars = pd.DataFrame({"open": 100.0, "high": 100.0, "low": 100.0, "close": 100.0, "volume": 1e6, "prev": 100.0, "div": 0.0, "split": 0.0}, days)
    out, asked = {"until": days[-4]}, []

    def get(fund):
        asked.append(fund)
        d = files[fund][lambda x: x["day"] <= out["until"]]
        return d, datetime.combine(d["day"].iloc[-1].date(), datetime.min.time(), NY).replace(hour=20)

    monkeypatch.setattr(bot, "DIR", tmp_path / "forward-bot")
    monkeypatch.setattr(bot, "lid_closed", lambda: False)
    monkeypatch.setattr(cc, "CACHE", tmp_path / "cache")
    monkeypatch.setattr(cc, "_get", get)
    monkeypatch.setattr(cc.time, "sleep", lambda s: None)
    monkeypatch.setattr(sb, "yahoo", lambda syms, start: {s: bars for s in syms})
    cc.target.cache_clear()
    bot._write("settings.json", bot.DEFAULTS | {"running": True})

    def at(day, hour):
        cc.tick(datetime(*day, hour, tzinfo=NY).timestamp())
        return json.loads((tmp_path / "forward-bot" / "crowd_clock.json").read_text(encoding="utf-8"))

    assert "no versions picked for 2025" in at((2025, 12, 30), 22)["error"] and not asked
    late = at((2025, 12, 31), 22)  # its orders fill in 2026, so the 2026 pick is used
    assert "ProShares has no 2025-12-31 row" in late["error"] and asked == ["TQQQ"] and not late["orders"]
    out["until"] = pd.Timestamp("2025-12-31")
    ledger = at((2025, 12, 31), 23)
    assert ledger["error"] is None and len(asked) == 1 + len(cc.ALL)
    old = pd.concat(files.values())[lambda x: x["day"] <= "2025-12-31"]
    flow = cc.flows(*(old.pivot(index="day", columns="fund", values=k) for k in ("nav", "aum")))
    want = {s: w for s, w in cc.weights(*cc.exposure(flow, cc.picks(2026)).iloc[-1]).items() if w > 1e-9}
    assert {o["sym"]: o["to"] for o in ledger["orders"]} == pytest.approx(want, abs=1e-5)
    assert len(pd.read_csv(tmp_path / "cache" / "2025-12-31.csv")) == len(cc.ALL)
    out["until"] = days[-1]
    ledger = at((2026, 1, 2), 22)
    held = {s: ledger["positions"].get(s, {"weight": 0.0})["weight"] for s in want}  # a target under one share buys nothing
    assert ledger["error"] is None and held == pytest.approx(want, abs=2e-3)
    assert cc.status()["state"] == "running"
