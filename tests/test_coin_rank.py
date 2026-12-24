"""The order of the crypto picks: every setup stays, the best-ranked coin comes first, and the shared maths of the Coin Pick Book."""
import numpy as np
import pandas as pd
import pytest

from lemma.screener import coin_rank as cr


def _day(n=60, days=90):
    """Coins C00 to C59; the higher the number, the more it is bought, the cheaper it is to hold and the less the crowd is in it."""
    ix, names, rng = pd.date_range(end="2026-12-23", periods=days, freq="D", tz="UTC"), [f"C{i:02d}USDT" for i in range(n)], np.random.default_rng(1)
    good = np.linspace(-1, 1, n)
    frame = lambda x: pd.DataFrame(np.broadcast_to(x, (days, n)) * (1 + .001 * rng.standard_normal((days, n))), ix, names)
    close = pd.DataFrame(100 * np.exp(np.cumsum(.03 * rng.standard_normal((days, n)), 0)), ix, names)
    return {"close": close, "qv": frame(1e8), "taker": frame(.5 + .05 * good), "fund": frame(-1e-3 * good), "oi": frame(1e6), "oiv": frame(1e7),
            "ls": frame(2 - good), "tta": frame(2 - good)}


def test_the_ranking_says_why(monkeypatch):
    monkeypatch.setattr(cr, "_bans", lambda: ({"C59": [1.5]}, {}, {"borrow": 1.0, "jump": .1, "days": 60}))
    got = cr.build(_day())
    assert got["day"] == "2026-12-23" and got["of"] == 60
    best, worst = got["coins"]["C58USDT"], got["coins"]["C00USDT"]
    assert best["long"]["place"] <= 6 and best["long"]["grade"] in "ABC" and best["short"]["grade"] == "F"
    assert worst["short"]["place"] <= 6 and worst["short"]["grade"] in "ABC" and worst["long"]["grade"] == "F"
    first = next(x["short"] for x in got["coins"].values() if x["short"]["place"] == 1)
    assert (first["grade"], first["wins"], first["beats"]) == ("A", 57, 55)
    buyers = "buyers were more active than in 98% of coins"
    assert buyers in best["long"]["why"] and buyers in best["short"]["against"]
    held = got["coins"]["C59USDT"]["long"]
    assert held["place"] == 60 and held["grade"] == "F" and held["against"][0] == "borrowing costs 150% a year"  # last, never left out


def test_every_setup_stays_and_only_the_order_changes(monkeypatch):
    side = lambda place: {"place": place, "of": 100, "grade": "A", "beats": 50, "wins": 44, "why": [], "against": []}
    ranks = {"day": "2026-12-23", "of": 100, "coins": {"GOODUSDT": {"long": side(2), "short": side(99)}, "BADUSDT": {"long": side(98), "short": side(3)}}}
    monkeypatch.setattr(cr, "today", lambda now=None: ranks)
    rows = [{"symbol": f"{v}:{s}USDT.P", "side": d, "n": n} for n, (v, s, d) in enumerate(
        [("BINANCE", "BAD", "long"), ("BYBIT", "ODD", "long"), ("BINANCE", "GOOD", "long"), ("BINANCE", "NEW", "short"), ("BINANCE", "BAD", "short"),
         ("BINANCE", "GOOD", "long")])]
    coins = [{"symbol": "BINANCE:GOODUSDT.P"}, {"symbol": "BYBIT:ODDUSDT.P"}]
    got, info = cr.tag([dict(r) for r in rows], coins)
    assert [r["n"] for r in got] == [2, 5, 4, 1, 3, 0]  # a coin without a rank sits in the middle, in its old order
    assert got[0]["coin_rank"]["place"] == 2 and got[3]["coin_rank"] is None
    assert coins[0]["coin_rank"]["short"]["place"] == 99 and coins[1]["coin_rank"] is None
    assert info["day"] == "2026-12-23" and info["error"] is None and "2026-12-23" in info["note"]


def test_without_the_facts_the_old_order_stands(monkeypatch, tmp_path):
    monkeypatch.setattr(cr, "DATA", tmp_path)
    rows = [{"symbol": "BINANCE:BUSDT.P", "side": "long"}, {"symbol": "BINANCE:AUSDT.P", "side": "short"}]
    got, info = cr.tag(rows, None)
    assert [r["symbol"] for r in got] == ["BINANCE:BUSDT.P", "BINANCE:AUSDT.P"] and got[0]["coin_rank"] is None
    assert info["day"] is None and info["error"].startswith("No coin ranking today")


def test_a_half_written_day_is_not_ranked(monkeypatch, tmp_path):
    monkeypatch.setattr(cr, "DATA", tmp_path)
    ix, names = pd.date_range(end="2026-12-23", periods=10, freq="D", tz="UTC"), [f"C{i}USDT" for i in range(20)]
    d = pd.DataFrame([{"sym": s, "day": t, "close": 1.0, "qv": 1.0, "taker": .5, "oi": 1.0, "oiv": 1.0, "ls": 1.0, "tta": 1.0} for t in ix for s in names])
    for folder in ("ml_crypto", "flow_v2"):
        (tmp_path / folder).mkdir()
    d.to_parquet(tmp_path / "ml_crypto/days.parquet")
    pd.DataFrame(0.0, ix, names).to_parquet(tmp_path / "flow_v2/funding.parquet")
    d.iloc[:-15].to_parquet(tmp_path / "flow_v2/metrics.parquet")  # the last day has 5 of 20 coins so far
    D = cr.facts()
    assert f"{D['close'].index[-1]:%Y-%m-%d}" == "2026-12-22" and len(D["close"]) == cr.ROWS
    with pytest.raises(RuntimeError, match="the newest coin facts are of 2026-12-22"):
        cr.today(pd.Timestamp("2026-12-30", tz="UTC").timestamp())


def test_the_usual_move_goes_on_from_the_sums_before_the_window():
    rng = np.random.default_rng(3)
    ix = pd.date_range("2024-01-01", periods=900, freq="D", tz="UTC")
    close = pd.DataFrame(np.exp(np.cumsum(.05 * rng.standard_normal((900, 3)), 0)), ix, list("abc"))
    r2 = np.log(close).diff() ** 2
    whole = np.sqrt(7 * (.35 * r2.ewm(alpha=.06, min_periods=20).mean() + .65 * r2.ewm(halflife=756, min_periods=20).mean())).iloc[-1]
    past = cr.slow_sums(close.iloc[:760])
    assert np.allclose(cr.usual_move(close.iloc[-232:], [.35, 0, "slow"], past), whole, rtol=1e-5)
    assert not np.allclose(cr.usual_move(close.iloc[-100:], [.35, 0, "slow"], past), whole, rtol=1e-3)  # sums older than the window are not used


def test_levels_by_side():
    rule, move = cr.RULES["2027"], pd.Series({"X": .2, "WILD": .5})
    stop, target = cr.levels(move, "short", rule)
    assert stop["X"] == pytest.approx(min(np.expm1(rule["up98"] * .2), .6)) and stop["WILD"] == cr.WIDEST and 0 < target["WILD"] <= .95
    stop, target = cr.levels(move, "long", rule)
    assert stop["X"] == pytest.approx(1 - np.exp(rule["dn98"] * .2)) and target["X"] == pytest.approx(np.expm1(rule["up95"] * .2))


def test_a_crypto_scan_carries_the_order_and_other_markets_do_not(monkeypatch):
    from lemma.screener import scan
    monkeypatch.setattr(scan, "strategies", lambda *a, **k: [])
    monkeypatch.setattr(scan, "_universe", lambda *a: ([], {}, ""))
    monkeypatch.setattr(scan, "_pump_flags", lambda *a: {})
    monkeypatch.setattr(cr, "today", lambda now=None: {"day": "2026-12-23", "of": 150, "coins": {}})
    got = scan.scan("crypto", "swing")
    assert got["coin_order"]["day"] == "2026-12-23" and got["coin_order"]["of"] == 150 and got["rows"] == []
    assert "coin_order" not in scan.scan("us", "swing")
