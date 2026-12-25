"""Nasdaq Day Book in shares on paper: the signals against the reviewer's own code on the same made-up minutes, the three settled readings, the fees,
and the real tick() of both accounts over Thanksgiving and Christmas. LSE's minutes may not be passed on, so no real ones are here."""
from __future__ import annotations

import importlib
import json
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from lemma.forwardtest import bot
from lemma.forwardtest import nq_day_book as nq
from lemma.forwardtest import nq_day_shares as m

REVIEW = Path(__file__).resolve().parents[1] / "scripts/research/round23/review_nq_shares"
FIRST, LAST = date(2026, 11, 2), date(2026, 12, 31)
EX = pd.Timestamp("2026-12-21")  # both funds pay a dividend that day
SOLD = (date(2026, 11, 25), date(2026, 12, 18), date(2026, 12, 23))  # weak afternoons before the two half sessions and the dividend


def days(a: date = FIRST, b: date = LAST) -> list[date]:
    out = [m.session(a - timedelta(days=1), 1)]
    while (d := m.session(out[-1], 1)) <= b:
        out.append(d)
    return out


@pytest.fixture(scope="module")
def made() -> dict[date, nq.Bars]:
    """Minutes of a random walk in cents, wild and calm days, so that band, fade and night all get their turn."""
    rng, out, px = np.random.default_rng(5), {}, {"QQQ": 610.0, "SPY": 690.0}
    for d in days():
        t = pd.date_range(f"{d} 09:30", periods=395, freq="1min", tz=nq.NY).tz_convert("UTC")
        vol, drift = rng.choice([2e-4, 4e-4, 9e-4]), rng.normal(0, 6e-5)
        out[d] = {}
        for s in m.PART:
            step = rng.normal(drift, vol, 396)
            if d in SOLD:
                step[250:376] -= 3e-4
            path = px[s] * np.exp(rng.normal(0, 0.004) + np.cumsum(step))
            o, c = path[:-1], path[1:]
            hi, lo = np.maximum(o, c) * (1 + vol * rng.random(395)), np.minimum(o, c) * (1 - vol * rng.random(395))
            out[d][s] = pd.DataFrame({"open": o, "high": hi, "low": lo, "close": c, "volume": rng.integers(50, 5000, 395) * 1.0}, t).round(2)
            px[s] = c[-1]
    return out


@pytest.fixture(scope="module")
def daily(made) -> dict[str, pd.DataFrame]:
    """The auction prints a few cents off the last trade."""
    t = [pd.Timestamp(d) for d in made]
    return {s: pd.DataFrame({"close": [round(b[s]["close"].iloc[389] + 0.07, 2) for b in made.values()], "div": np.where(np.array(t) == EX, 0.8, 0.0)}, t)
            for s in m.PART}


@pytest.fixture
def review(made, daily, monkeypatch):
    """The reviewer's rebuild.py on these minutes. It reads its files on import, so the two readers are swapped for that moment."""
    def load(path, *_a, **_k):
        five = np.stack([b[Path(path).stem].to_numpy()[:390].reshape(78, 5, 5) for b in made.values()])
        return {"days": np.array([str(d) for d in made]), "o": five[:, :, 0, 0], "o1": five[:, :, 1, 0], "c": five[:, :, 4, 3], "v": five[..., 4].sum(2),
                "pv": (five[..., 1:4].mean(3) * five[..., 4]).sum(2)}

    def table(path, *_a, **_k):
        d = daily[Path(path).stem.removesuffix("_yahoo")]
        return pd.DataFrame({"Close": d["close"], "Open": d["close"], "Dividends": d["div"]})

    monkeypatch.syspath_prepend(str(REVIEW))
    monkeypatch.setattr(sys, "dont_write_bytecode", True)
    saved = sys.modules.pop("rebuild", None)
    with monkeypatch.context() as at_import:
        at_import.setattr(np, "load", load)
        at_import.setattr(pd, "read_parquet", table)
        rb = importlib.import_module("rebuild")
    yield rb
    sys.modules.pop("rebuild", None)
    if saved:
        sys.modules["rebuild"] = saved


def test_the_signals_are_the_reviewers(made, daily, review):
    every = list(made)
    full = [d for d in every if nq.kind(d) == "full"]
    get = {d: {s: nq.session(b) for s, b in made[d].items()} for d in full}.__getitem__
    seen = {"band": 0, "fade": 0, "vote": 0}
    for s, his in (("QQQ", review.PQ), ("SPY", review.PS)):
        band, fade, valid, vote, _, z = his
        for i, d in enumerate(full):
            k = every.index(d)
            x = get(d)[s]
            assert (x.close[m.VOTE] < x.close[m.LOOKS]).mean() == vote[k]
            seen["vote"] += vote[k] > 0
            if i > nq.LOOK:
                assert valid[k]
                t = m.day_trades(s, d, full[i - nq.LOOK:i], get, daily)
                assert t["z"] == pytest.approx(z[k], abs=1e-12)
                assert t["band"] == pytest.approx(band[k], abs=1e-12) and t["fade"] == pytest.approx(fade[k], abs=1e-12)
                seen["band"], seen["fade"] = seen["band"] + t["band"].any(), seen["fade"] + t["fade"].any()
    assert min(seen.values()) >= 1, seen


def test_the_open_readings_are_the_labs():
    # an account of 10 shares: the step is 2.5 of them, and 2.6 wanted shares are 3, not 2
    want = np.array([0.2, 0.26, 0.54, 0.55, 0.56, 0.31, 0.3, 0.04, -0.24, -0.26, 0.0])
    assert m.held(want, 10.0).tolist() == [0, 3, 3, 6, 6, 3, 3, 0, 0, -3, 0]
    for y in (2026, 2027):
        w = m.weights(y)
        assert w["fade_QQQ"] == w["fade_SPY"] == 0.5
        assert w["band_QQQ"] + w["band_SPY"] == pytest.approx(1, abs=1e-5) and w["night_QQQ"] + w["night_SPY"] == pytest.approx(1, abs=1e-5)
    with pytest.raises(RuntimeError, match="no weights chosen for 2028"):
        m.weights(2028)


def test_the_fees_of_an_order():
    assert m.fee(0, 700, True, 0.01) == 0
    assert m.fee(10, 700, False, 0.01) == pytest.approx(0.35 + 0.032 + 0.10)
    assert m.fee(200, 700, True, 0.005) == pytest.approx(0.70 + 0.64 + 1.0 + 200 * 700 * 20.6e-6 + 200 * 0.000195)


@pytest.fixture
def desk(made, daily, monkeypatch, tmp_path):
    monkeypatch.setattr(bot, "_dir", lambda market="crypto": tmp_path)
    monkeypatch.setattr(bot, "settings", lambda market="crypto": {"running": True})
    monkeypatch.setattr(bot, "lid_closed", lambda: False)
    monkeypatch.setattr(m, "CACHE", tmp_path / "bars")
    monkeypatch.setattr(m, "fetch", lambda s, d: made[d][s])
    monkeypatch.setattr(m.sb, "yahoo", lambda syms, since: daily)

    def run(now: float) -> list[dict]:
        m.tick(now)
        return [json.loads((tmp_path / b.file).read_text(encoding="utf-8")) for b in m.BOOKS]
    return run


def ny(d: date, hour: int = 8) -> float:
    return datetime(d.year, d.month, d.day, hour, tzinfo=m.NY).timestamp()


def test_both_accounts_through_two_holidays(desk, made, daily, monkeypatch):
    first = date(2026, 11, 24)
    assert [x["last"] for x in desk(ny(first))] == ["2026-11-23"] * 2  # the 24th had not opened: it is the first session
    assert not desk(m.first_try(first) - 60)[0]["days"]
    todo = days(first)
    assert date(2026, 11, 26) not in todo and nq.kind(date(2026, 11, 26)) == "half"  # Thanksgiving: only the futures trade
    for d in todo:
        half, whole = desk(m.first_try(d))
        assert half["error"] is whole["error"] is None and half["last"] == whole["last"] == str(d)
        assert not half["positions"]                                                 # flat every night
        assert not (nq.kind(d) == "half" and whole["positions"])                     # no night after a half session
    assert {t["piece"] for t in half["trades"]} == {"day"} and {t["piece"] for t in whole["trades"]} == {"day", "night"}

    eq = {x["day"]: x["equity"] for x in whole["days"]}
    nights = [t for t in whole["trades"] if t["piece"] == "night"]
    assert {"2026-11-27", "2026-12-21", "2026-12-24"} <= {t["closed"] for t in nights}  # two are sold at the open of a half session
    for t in nights:
        a, b = date.fromisoformat(t["opened"]), date.fromisoformat(t["closed"])
        assert m.session(a, 1) == b and t["entry"] == daily["QQQ"]["close"].at[pd.Timestamp(a)]
        assert t["exit"] == made[b]["QQQ"]["open"].iloc[0] and t["qty"] % 1 == 0
        assert t["qty"] >= 0.25 * eq.get(str(m.session(a, -1)), 10_000) / made[a]["QQQ"]["open"].iloc[0]
        gross = t["qty"] * (t["exit"] - t["entry"] + (0.85 * 0.8 if pd.Timestamp(b) == EX else 0))
        buy, sell = m.fee(t["qty"], t["entry"], False, 0.005), m.fee(t["qty"], t["exit"], True, 0.005)
        with_day = any(x["piece"] == "day" and x["closed"] == t["opened"] for x in whole["trades"])
        assert t["pnl"] == pytest.approx(gross - sell - buy, abs=0.011) or (with_day and t["pnl"] == pytest.approx(gross - sell, abs=0.011))
    assert whole["equity"] == pytest.approx(10_000 + sum(t["pnl"] for t in whole["trades"]), abs=0.5)

    monkeypatch.setattr(m, "fetch", lambda s, d: made[LAST][s].set_axis(made[LAST][s].index + pd.Timedelta(days=4)))
    L = desk(ny(date(2027, 1, 5), 23))[1]                                             # Yahoo has no row of 4 January: said, and nothing moves
    assert "Yahoo has no" in L["error"] and L["equity"] == whole["equity"] and L["last"] == str(LAST)
    s = m.status()
    assert [x["rule"] for x in s] == ["us-nasdaq-day-half", "us-nasdaq-day-shares"] and [x["equity0"] for x in s] == [13_500, 10_000] and json.dumps(s)


def test_a_missing_minute_waits(made, monkeypatch, tmp_path):
    monkeypatch.setattr(m, "CACHE", tmp_path)
    day = date(2026, 11, 3)
    monkeypatch.setattr(m, "fetch", lambda s, d: made[d][s].drop(made[d][s].index[200]))
    with pytest.raises(RuntimeError, match="1 QQQ minutes of 2026-11-03 are missing"):
        m.session_bars(day, m.first_try(day) + 60)
    assert not list(tmp_path.iterdir())


def test_an_empty_or_split_close_is_refused(made, daily):
    # an empty close of the day before once gave a day without trades and no error
    get = lambda d: {s: nq.session(b) for s, b in made[d].items()}
    for bad in (float("nan"), 0.0, 300.0):
        broken = {s: f.copy() for s, f in daily.items()}
        broken["SPY"].loc[pd.Timestamp("2026-12-09"), "close"] = bad
        L = {**m.sb.BLANK, "equity": 13_500.0, "peak": 13_500.0, "positions": {}, "trades": [], "days": []}
        with pytest.raises(RuntimeError, match="Yahoo's SPY close of 2026-12-09"):
            m.play(L, date(2026, 12, 10), get, broken, night=False)


def test_the_stop_rule_ends_the_account_flat(made, daily):
    get = lambda d: {s: nq.session(b) for s, b in made[d].items()}
    L = {**m.sb.BLANK, "equity": 8_600.0, "peak": 12_000.0, "positions": {}, "trades": [], "days": []}
    m.play(L, date(2026, 12, 10), get, daily, night=True)
    assert L["killed"] == "2026-12-10" and not L["positions"] and not L["orders"]
