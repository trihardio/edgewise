"""Lock-up Fade on paper gives the us_factory lab's trades and daily results, and its real tick runs offline."""
import json

import numpy as np
import pandas as pd
import pytest

from edgewise.forwardtest import bot
from edgewise.forwardtest import lockup_fade as lf
from edgewise.forwardtest import stock_book as sb
from edgewise.forwardtest import us_filings as uf

COLS = ["close", "volume", "div", "split"]


@pytest.fixture(scope="module")
def lab():
    """33 stocks of 2019 and 2020 that rose, their bars as they stood then, and the lab's trades and daily returns."""
    with np.load(bot.ROOT / "tests/fixtures/round19/lockup_fade.npz") as z:
        meta = json.loads(str(z["meta"]))
        days = {s: pd.DatetimeIndex(z[f"{s}_d"].astype("datetime64[D]")) for s in [x["sym"] for x in meta["ipos"]] + ["IWM"]}
        bars = {s: pd.DataFrame(z[s].astype(float), d, COLS) for s, d in days.items()}
        ret = pd.Series(z["ret"], pd.DatetimeIndex(z["ret_d"].astype("datetime64[D]")))
    return meta, {s: b.assign(open=b.close, high=b.close, low=b.close) for s, b in bars.items()}, ret


def test_same_trades_and_daily_results_as_the_lab(lab):
    meta, bars, ret = lab
    ipos = {x["cik"]: x for x in meta["ipos"]}
    covers = {x["cik"]: x["covers"] for x in meta["ipos"]}
    rules, got = lf.config()["picks"]["2026"], []
    L = sb.BLANK | {"equity": 1e5, "peak": 1e5, "positions": {}, "orders": [], "trades": [], "days": []}
    moves = {s: b.assign(r=lf.growth(b)) for s, b in bars.items()}
    for d in ret.index:
        before = uf.sessions()[uf.sessions().searchsorted(d) - 1]
        new = lf.orders(before, ipos, lf.coming(ipos, d, rules) if d <= pd.Timestamp("2020-06-30") else {},
                        {s: b[b.index <= before] for s, b in bars.items()}, covers, lf.SHARE / 5)
        got += [[*o["sym"].split("|"), str(d.date()), o["exit"]] for o in new]
        L["orders"] += new
        lf.play(L, {s: m.loc[d] for s, m in moves.items() if d in m.index}, float(moves["IWM"]["r"].get(d, 0)), str(d.date()))
    assert sorted(got) == sorted(meta["trades"])
    mine = pd.Series([x["ret_pct"] / 100 for x in L["days"]], ret.index)
    assert mine.corr(ret) > 0.999
    assert (mine - ret).abs().max() < 0.004  # the lab lets each version grow on its own; here they share one account
    assert not L["positions"]


def test_a_short_pays_costs_borrow_and_gains_from_a_fall():
    L = sb.BLANK | {"equity": 1e5, "peak": 1e5, "positions": {}, "trades": [], "days": [], "orders": [
        {"sym": "NEW|15/+0/both/10m", "at": "close", "short": 0.05, "exit": "2026-03-04", "until": "2026-03-05", "cost": 0.0013}]}

    def bar(price, r):
        return {"NEW": pd.Series({"close": price, "volume": 1.0, "split": 0.0, "r": r})}

    lf.play(L, bar(100.0, 0.02), 0.0, "2026-03-03")
    assert L["equity"] == pytest.approx(1e5 - 5000 * 0.0013)
    assert L["positions"]["NEW|15/+0/both/10m"]["qty"] == -50
    lf.play(L, bar(90.0, -0.10), 0.01, "2026-03-04")
    pnl = 5000 * (0.10 + 0.01 - 0.25 / 252) - 5000 * 0.0013 - 4500 * 0.0013
    assert L["equity"] == pytest.approx(1e5 + pnl) and L["trades"][0]["pnl"] == round(pnl, 2)


def test_a_first_prospectus_counts_and_a_later_one_does_not(monkeypatch):
    files = {"1": [("424B4", "2026-06-10"), ("S-1/A", "2026-06-01"), ("S-1", "2026-05-01")],
             "2": [("424B4", "2026-06-10"), ("424B4", "2024-03-01"), ("S-1", "2024-01-01")], "3": [("424B4", "2026-06-10")]}
    monkeypatch.setattr(uf, "company", lambda cik, whole=False: {"tickers": [], "name": cik, "filings": files[cik]})
    ipos = {}
    for cik in files:
        lf.add(ipos, cik, "2026-06-10")
    assert ipos == {"1": {"filed": "2026-06-10", "name": "1"}}


def test_the_real_tick_shorts_and_covers(lab, monkeypatch, tmp_path):
    meta, bars, _ = lab
    trade = next(t for t in meta["trades"] if t[1] == "15/+0/both/10m")
    x = next(i for i in meta["ipos"] if i["sym"] == trade[0])
    monkeypatch.setattr(bot, "DIR", tmp_path / "bot")
    monkeypatch.setattr(bot, "lid_closed", lambda: False)
    monkeypatch.setattr(lf, "versions", lambda day: lf.config()["picks"]["2026"])  # the fixture is from 2019 and 2020
    monkeypatch.setattr(lf, "IPOS", tmp_path / "ipos.json")
    before = uf.sessions()[uf.sessions().searchsorted(pd.Timestamp(trade[2])) - 1]
    lf.IPOS.write_text(json.dumps({"through": str(before.date()), "list": {x["cik"]: {"filed": x["filed"], "name": "New Co"}}}))
    monkeypatch.setattr(uf, "index_days", lambda since, upto: [upto])
    monkeypatch.setattr(uf, "day_index", lambda day, forms: [])
    monkeypatch.setattr(uf, "company", lambda cik, whole=False: {"tickers": [x["sym"]], "name": "New Co", "filings": []})
    monkeypatch.setattr(uf, "covers", lambda cik: x["covers"])
    clock = {}
    monkeypatch.setattr(sb, "yahoo", lambda syms, since: {s: bars[s].loc[:clock["day"]] for s in syms if s in bars})
    bot.save_settings(running=True)

    def evening(day):
        clock["day"] = pd.Timestamp(day)
        lf.tick(pd.Timestamp(f"{pd.Timestamp(day).date()} 20:00", tz="America/New_York").timestamp())
        return lf.status()

    s = evening(before)
    assert s["error"] is None and s["state"] == "running" and s["tier"] == "MOONSHOT"
    assert {o["sym"] for o in s["orders"]} == {x["sym"]}
    s = evening(trade[2])
    assert [p["symbol"] for p in s["positions"]] == [x["sym"], "IWM"] and s["positions"][0]["qty"] < 0
    s = evening(uf.after(trade[3], 4))
    assert s["positions"] == [] and s["closed"] >= 1
