"""Insider Scorecard on paper computes the us_factory lab's facts, spreads and picks, and its real tick runs offline."""
import json
import time
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from edgewise.forwardtest import bot
from edgewise.forwardtest import insider_score as iq
from edgewise.forwardtest import stock_book as sb
from edgewise.forwardtest import us_filings as uf

COLS = ["open", "high", "low", "close", "volume", "div", "split"]


@pytest.fixture(scope="module")
def lab():
    """Two evenings of 2026: raw purchases, bars, filings and share counts, with the facts and rankings the lab made of them."""
    with np.load(bot.ROOT / "tests/fixtures/round19/insider_score.npz") as z:
        out = json.loads(str(z["meta"]))
        for i, m in enumerate(out):
            days = pd.DatetimeIndex(z[f"days{i}"].astype("datetime64[D]"))
            m["bars"] = {s: pd.DataFrame(b.astype(float), days, COLS).dropna(subset=["close"]) for s, b in zip(m["syms"], z[f"bars{i}"], strict=True)}
            m["lab"] = pd.DataFrame(z[f"facts{i}"], m["ciks"], iq.model()["facts"])
    return out


@pytest.mark.parametrize("i", [0, 1])
def test_same_facts_spreads_and_picks_as_the_lab(lab, i):
    m, day = lab[i], pd.Timestamp(lab[i]["day"])
    state = json.loads(json.dumps(m["state"]))
    f = iq.facts(day, m["rows"], state, m["bars"], m["companies"])
    assert sorted(f.index) == sorted(m["ciks"])
    mine = f.loc[m["ciks"], [f"x_{n}" for n in m["lab"].columns]].to_numpy()
    assert np.abs(mine - m["lab"].to_numpy()).max() < 1e-3
    for cik, hs in zip(m["ciks"], m["hs"], strict=True):
        assert iq.half_spread(m["bars"][f.sym[cik]], day) == pytest.approx(hs if hs is not None else np.nan, abs=1e-6, nan_ok=True)
    got = {(p["sym"], x) for p in iq.choose(f, uf.after(day), state, m["bars"]) for x in p["for"]}
    want = {(f.sym[c], f"{h}|{t}") for h in iq.HOLD for t in iq.TOP for c, q in zip(m["ciks"], m["q"][str(h)], strict=True) if q >= float(t)}
    assert got == want and want


def test_orders_respect_slots_held_stocks_and_the_last_day(monkeypatch, tmp_path):
    monkeypatch.setattr(iq, "CACHE", tmp_path)
    picks = [{"sym": f"S{n}", "for": ["3|0.9"], "score": {"3": n, "5": 0, "10": 0}, "half": 0.01, "why": "x"} for n in range(8)]
    iq._save("state.json", {"through": "2026-12-16", "entry": "2026-12-17", "picks": picks})
    held = {"S7|3|0.9|5": {"day": "2026-12-16", "weight": 0.016}, "OLD|3|0.9|5": {"day": "2026-12-14", "weight": 0.016}}
    out = iq.decide(pd.Timestamp("2026-12-16"), {"positions": held})
    assert [(o["sym"], o["at"]) for o in out if "sell" in o] == [("OLD|3|0.9|5", "close")]
    five, ten = ([o["sym"].split("|")[0] for o in out if "buy" in o and o["sym"].endswith(f"|{n}")] for n in (5, 10))
    assert five == ["S6", "S5", "S4"]  # the best is held, and the lot sold at the close still fills a slot at the open
    assert ten == [f"S{n}" for n in range(7, -1, -1)]
    assert iq.slip("S6|3|0.9|5", 10.0) == pytest.approx(0.1)


FORM = """<ACCEPTANCE-DATETIME>20261216203000
<ownershipDocument><issuer><issuerCik>0000000009</issuerCik><issuerTradingSymbol>abc</issuerTradingSymbol></issuer>
<reportingOwner><reportingOwnerId><rptOwnerCik>77</rptOwnerCik></reportingOwnerId><reportingOwnerRelationship><isDirector>1</isDirector>
<isOfficer>true</isOfficer><isTenPercentOwner>0</isTenPercentOwner><officerTitle>Chief Executive Officer</officerTitle>
</reportingOwnerRelationship></reportingOwner><nonDerivativeTable>
<nonDerivativeTransaction><transactionDate><value>2026-12-15</value></transactionDate><transactionCoding><transactionCode>P</transactionCode>
</transactionCoding><transactionAmounts><transactionShares><value>40000</value></transactionShares><transactionPricePerShare><value>10</value>
</transactionPricePerShare></transactionAmounts><postTransactionAmounts><sharesOwnedFollowingTransaction><value>50000</value>
</sharesOwnedFollowingTransaction></postTransactionAmounts></nonDerivativeTransaction>
<nonDerivativeTransaction><transactionDate><value>2026-12-16</value></transactionDate><transactionCoding><transactionCode>S</transactionCode>
</transactionCoding><transactionAmounts><transactionShares><value>1</value></transactionShares></transactionAmounts></nonDerivativeTransaction>
</nonDerivativeTable></ownershipDocument>"""


def test_a_form_4_is_read_like_the_lab_table():
    r = uf.purchases(FORM)
    assert (r["cik"], r["tk"], r["ins"], r["sh"], r["px"], r["val"], r["own"]) == ("0000000009", "ABC", "0000000077", 40000, 10, 400000, 50000)
    assert r["kd"] == "2026-12-17T01:30:00+00:00" and r["ed0"] == r["ed1"] == "2026-12-15"
    assert r["dir"] and r["off"] and not r["ten"] and iq.ceo(r["title"])
    assert uf.purchases(FORM.replace("<transactionCode>P", "<transactionCode>A")) is None


def test_the_real_tick_reads_buys_and_sells(monkeypatch, tmp_path):
    """One stock bought by its chief executive on 2026-12-15, from the SEC's list to the ledger."""
    monkeypatch.setattr(bot, "DIR", tmp_path / "bot")
    monkeypatch.setattr(bot, "lid_closed", lambda: False)
    monkeypatch.setattr(iq, "CACHE", tmp_path / "cache")
    m = json.loads(json.dumps(iq.model()))
    m["state"] |= {"through": "2026-12-15", "recent": [], "bought": {}}
    for h in iq.HOLD:
        m["years"]["2026"][str(h)]["cut"] = {"0.9": -9.0, "0.95": 9.0}
    monkeypatch.setattr(iq, "model", lambda: m)
    monkeypatch.setattr(uf, "index_days", lambda since, upto: [d.date() for d in pd.bdate_range(since, upto)[1:]])
    monkeypatch.setattr(uf, "listed", lambda day: {"0000000009": ["ABC"]})
    monkeypatch.setattr(uf, "day_index", lambda day, forms: [("4", "0000000009", str(day), "edgar/data/9/a.txt")] if day.day == 16 else [])
    monkeypatch.setattr(uf, "_get", lambda path: FORM.encode())
    monkeypatch.setattr(uf, "company", lambda cik, whole=False: {"tickers": ["ABC"], "name": "ABC", "filings": [("8-K", "2026-12-16")]})
    monkeypatch.setattr(uf, "covers", lambda cik: [("2026-11-05", 2e7)])
    days = uf.sessions()[(uf.sessions() >= "2025-01-01") & (uf.sessions() <= "2026-12-31")]
    px = 10 + 0.1 * np.sin(np.arange(len(days)))
    bar = pd.DataFrame({"open": px, "high": px + 0.05, "low": px - 0.05, "close": px, "volume": 1e6, "div": 0.0, "split": 0.0}, days)
    clock = {}
    monkeypatch.setattr(sb, "yahoo", lambda syms, since: {s: bar.loc[:clock["day"]].assign(prev=bar["close"].shift(1)) for s in syms})
    bot.save_settings(running=True)

    def evening(day):
        clock["day"] = pd.Timestamp(day)
        now = pd.Timestamp(f"{day} 23:00", tz="America/New_York").timestamp()
        monkeypatch.setattr(sb, "time", SimpleNamespace(time=lambda: now))  # stock_book also looks at the real clock
        iq.tick(now)
        return iq.status()

    began = time.time()
    s = evening("2026-12-16")
    assert s["error"] is None and s["state"] == "running" and s["tier"] == "MOONSHOT"
    assert [(o["sym"], o["at"], o["lots"]) for o in s["orders"]] == [("ABC", "open", 6)]  # 3 holds x 2 slot counts, top 10% only
    s = evening("2026-12-17")
    assert [(p["symbol"], p["lots"], p["day"]) for p in s["positions"]] == [("ABC", 6, "2026-12-17")] and not s["orders"]
    for day in ("2026-12-18", "2026-12-21"):
        s = evening(day)
    assert [(o["sym"], o["at"], o["lots"]) for o in s["orders"]] == [("ABC", "close", 2)]  # three sessions after the entry session
    s = evening("2026-12-22")
    assert s["positions"][0]["lots"] == 4 and {t["closed"] for t in s["trades"]} == {"2026-12-22"}
    assert time.time() - began < 15


def test_filings_that_were_not_all_read_stop_the_buys_only(monkeypatch, tmp_path):
    monkeypatch.setattr(iq, "CACHE", tmp_path)
    iq._save("state.json", {"through": "2026-12-15", "entry": "2026-12-16", "picks": [{"sym": "S", "for": ["3|0.9"]}]})
    out = iq.decide(pd.Timestamp("2026-12-16"), {"positions": {"OLD|3|0.9|5": {"day": "2026-12-14", "weight": 0.016}}})
    assert [o["sym"] for o in out] == ["OLD|3|0.9|5"]
