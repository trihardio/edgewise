"""Crypto Flow Book v2 on paper (forwardtest/flow_v2.py) against the round 19 lab's own weights on 60 real coins."""
import io
import json
import urllib.error
import zipfile

import numpy as np
import pandas as pd
import pytest

from edgewise.forwardtest import bot
from edgewise.forwardtest import flow_book as fb
from edgewise.forwardtest import flow_v2 as f
from edgewise.forwardtest import trend_book as tb

FIXTURE = bot.ROOT / "tests/fixtures/round19/flow_v2.npz"  # made by scripts/research/round19/wire_flow_v2.py fixture
TODAY = pd.Timestamp("2026-12-22", tz="UTC")


@pytest.fixture(scope="module")
def lab():
    z = np.load(FIXTURE)
    end, coins = pd.Timestamp(str(z["last"]), tz="UTC"), list(z["coins"])
    days = lambda n: pd.date_range(end=end, periods=n, freq="D")
    P = {k: pd.DataFrame(z[k].astype(float), days(len(z[k])), coins) for k in ("close", "qv", "taker", "fund", *f.FACTS)}
    want = {k: pd.DataFrame(x, days(6), coins) for k, x in zip(("grid", "trend", "scaled", "band"), z["want"], strict=True)}
    return P, want, {k: pd.DataFrame(z[k], days(6), coins) for k in ("ret", "net")}


def mine(P, day):
    """The live module's grid, trend and scaled weights for `day`, given only the 98 closed days it reads."""
    D = {k: v.loc[:day].iloc[-98:] for k, v in P.items()}
    long, c = P["close"].loc[:day].iloc[-160:], D["close"]
    rank = D["qv"].rolling(30, min_periods=15).median().rank(axis=1, ascending=False).reindex(long.index)
    t = tb.weights(long, rank, c.notna().cumsum().where(c.notna()).reindex(long.index)).tail(f.WARM + 1)
    g = f.grid(D).tail(f.WARM + 1)
    return {"grid": g.iloc[-1], "trend": t.iloc[-1], "scaled": f.scaled(g + t, c).iloc[-1]}


def test_weights_are_the_labs(lab):
    P, want, _ = lab
    for day in want["grid"].index:
        got = mine(P, day)
        assert got["grid"].abs().sum() > 0.3
        for k, tol in (("grid", 1e-7), ("trend", 1e-7), ("scaled", 2e-5)):  # scaled: the smoothing starts 30 days back, not in 2020
            np.testing.assert_allclose(got[k], want[k].loc[day], atol=tol, err_msg=f"{k} {day.date()}")


def test_the_no_trade_band_is_the_labs(lab):
    _, want, day = lab
    A = want["band"]
    for d0, d1 in zip(A.index[:-2], A.index[1:-1], strict=True):  # the lab's last row has no next day to be held in
        held = A.loc[d0] * (1 + day["ret"].loc[d1]) / (1 + (A.loc[d0] * day["net"].loc[d1]).sum())
        np.testing.assert_allclose(f.band(want["scaled"].loc[d1], held), A.loc[d1], atol=1e-9)


def test_band_opens_closes_and_leaves_alone():
    w = f.band(pd.Series({"NEW": 0.01, "TINY": 0.001, "NEAR": 0.05, "FAR": -0.05}), pd.Series({"NEAR": 0.0515, "FAR": -0.04, "GONE": 0.001}))
    assert w.to_dict() == {"NEW": 0.01, "TINY": 0.0, "NEAR": 0.0515, "FAR": -0.05, "GONE": 0.0}


def test_held_is_the_ledger_at_todays_prices(tmp_path, monkeypatch):
    monkeypatch.setattr(bot, "DIR", tmp_path)
    assert f.held({}).empty
    bot._write(f.FILE, {**fb.BLANK, "equity": 100_000.0, "positions": {"A": {"qty": 100.0, "price": 100.0}, "B": {"qty": -10.0, "price": 500.0}}})
    h = f.held({"A": 110.0, "B": 500.0})
    assert h["A"] == pytest.approx(11_000 / 101_000) and h["B"] == pytest.approx(-5_000 / 101_000)


def rows(day, n=288):
    a = int(day.timestamp() * 1000)
    return [(a + i * 300_000, 100.0 + i, 2.0 + i / 288) for i in range(n)]


def test_archive_and_api_read_a_day_the_same_way(monkeypatch):
    day = TODAY - f.DAY
    head = "create_time,symbol,sum_open_interest,sum_open_interest_value,count_toptrader_long_short_ratio,count_long_short_ratio\n"
    stamp = lambda ms: pd.Timestamp(ms, unit="ms").strftime("%Y-%m-%d %H:%M:%S")
    body = head + "".join(f"{stamp(t)},X,{oi},{oi * 2},{r},{'' if i == 5 else r}\n" for i, (t, oi, r) in enumerate(rows(day)))
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("x.csv", body)
    monkeypatch.setattr(f.urllib.request, "urlopen", lambda *a, **k: io.BytesIO(buf.getvalue()))
    monkeypatch.setattr(f, "_get", lambda url, **k: [
        {"timestamp": t, "sumOpenInterest": oi, "sumOpenInterestValue": oi * 2, "longShortRatio": r} for t, oi, r in rows(day)])
    a, b = f.from_archive("X", day), f.from_api("X", day)
    assert a["oi"] == b["oi"] == 387.0 and a["oiv"] == 774.0 and a["tta"] == pytest.approx(b["tta"])
    assert a["ls"] != b["ls"] and a["ls"] == pytest.approx(b["ls"], rel=2e-3)  # the archive's empty row is left out
    monkeypatch.setattr(f, "_get", lambda url, **k: [{"timestamp": t, "longShortRatio": r, "sumOpenInterest": 1, "sumOpenInterestValue": 1}
                                                     for t, _, r in rows(day, 287)])
    with pytest.raises(RuntimeError, match="not complete"):
        f.from_api("X", day)


def test_history_resumes_and_a_late_day_raises(tmp_path, monkeypatch):
    monkeypatch.setattr(f, "CACHE", tmp_path)
    coins, days = [f"C{i}" for i in range(20)], pd.date_range(end=TODAY - f.DAY, periods=40, freq="D")
    u = pd.DataFrame(False, days, coins)
    u.iloc[-5:] = True
    asked, late = [], {"on": True}

    def api(sym, day):
        if late["on"]:
            raise RuntimeError("not complete yet")
        return dict.fromkeys(f.FACTS, 2.0)

    monkeypatch.setattr(f, "from_archive", lambda s, d: asked.append((s, d)) or (None if s == "C0" else dict.fromkeys(f.FACTS, 1.0)))
    monkeypatch.setattr(f, "from_api", api)
    with pytest.raises(RuntimeError, match="0 of 20 coins"):     # yesterday is not out yet: no guess, the account retries
        f.positioning(u, TODAY)
    late["on"] = False
    first, asked[:] = len(asked), []
    got = f.positioning(u, TODAY)
    assert first == 20 * 34 and {s for s, _ in asked} == {"C0"}  # only what the first try did not get
    assert (got["oi"].iloc[-1] == 2.0).all() and (got["oi"]["C1"].iloc[5:-1] == 1.0).all() and got["oi"].iloc[:5].isna().all().all()
    assert np.isnan(got["ls"]["C0"].iloc[6]) and got["ls"]["C0"].iloc[-10] == 2.0  # past the API's 28 days a gap stays a gap
    with pytest.raises(RuntimeError, match="left to fetch"):
        monkeypatch.setattr(f, "CACHE", tmp_path / "cold")
        f.positioning(u, TODAY, seconds=0)


def test_an_archive_file_that_does_not_exist_is_none(monkeypatch):
    def gone(url, **k):
        raise urllib.error.HTTPError(url, 404, "", None, None)
    monkeypatch.setattr(f.urllib.request, "urlopen", gone)
    assert f.from_archive("X", TODAY) is None


def test_funding_pages_are_joined(monkeypatch):
    a = int((TODAY - f.DAY).timestamp() * 1000)
    all_ = [{"symbol": f"C{i % 700}", "fundingTime": a + (i // 700) * 14_400_000 + 1, "fundingRate": "0.001"} for i in range(2100)]
    monkeypatch.setattr(f, "_get", lambda url, startTime, endTime, limit: [r for r in all_ if startTime <= r["fundingTime"] <= endTime][:limit])
    assert json.dumps(f._funding_day(TODAY - f.DAY).round(9).to_dict()) == json.dumps({f"C{i}": 0.003 for i in sorted(range(700), key=lambda i: f"C{i}")})
