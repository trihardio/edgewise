"""Nasdaq Day Book on paper: the module against the reviewer's own code on the same made-up minutes, the calendar, holes, the contract change,
whole contracts and the real tick(). LSE's minutes may not be passed on, so no real ones are here."""
from __future__ import annotations

import importlib
import json
import math
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from lemma.forwardtest import bot
from lemma.forwardtest import nq_day_book as nq

REVIEW = Path(__file__).resolve().parents[1] / "scripts/research/round22/review_nq_day"
FIRST, LAST = date(2026, 11, 2), date(2026, 12, 31)
ROLL = {"NQ": 0.0101, "ES": 0.0091}  # the new contract is dearer from Tuesday 15 December


def span(a: date, b: date) -> list[date]:
    return [a + timedelta(days=n) for n in range((b - a).days + 1) if nq.kind(a + timedelta(days=n)) == "full"]


@pytest.fixture(scope="module")
def made() -> dict[date, nq.Bars]:
    """Minutes of a random walk with quarter ticks: wild and calm days, so that the filter, the fade and every piece get their turn."""
    rng, out, px = np.random.default_rng(5), {}, {"NQ": 25_000.0, "ES": 6_900.0}
    for d in span(FIRST, LAST):
        t = pd.date_range(f"{d} 09:30", periods=395, freq="1min", tz=nq.NY).tz_convert("UTC")
        vol, drift = rng.choice([2e-4, 4e-4, 9e-4]), rng.normal(0, 6e-5)
        out[d] = {}
        for m in nq.MARKETS:
            jump = ROLL[m] if d == date(2026, 12, 15) else 0.0
            path = px[m] * np.exp(jump + rng.normal(0, 0.004) + np.cumsum(rng.normal(drift, vol, 396)))
            o, c = path[:-1], path[1:]
            q = lambda x: np.round(x * 4) / 4
            hi, lo = np.maximum(o, c) * (1 + vol * rng.random(395)), np.minimum(o, c) * (1 - vol * rng.random(395))
            out[d][m] = pd.DataFrame({"open": q(o), "high": q(hi), "low": q(lo), "close": q(c), "volume": rng.integers(50, 5000, 395) * 1.0}, t)
            px[m] = c[-1]
    return out


@pytest.fixture(scope="module")
def played(made) -> dict[int, dict[date, dict[str, nq.Session]]]:
    return {late: {d: {m: nq.session(b, late) for m, b in x.items()} for d, x in made.items()} for late in (0, 1)}


@pytest.fixture
def review(made, monkeypatch, tmp_path):
    """The reviewer's rebuild.py on these minutes: its input file written the way his grid.py does."""
    monkeypatch.syspath_prepend(str(REVIEW))
    monkeypatch.setattr(sys, "dont_write_bytecode", True)
    saved = sys.modules.pop("rebuild", None)
    rb = importlib.import_module("rebuild")
    monkeypatch.setattr(rb, "HERE", tmp_path)
    (tmp_path / "data").mkdir()
    every = [d for d in (FIRST + timedelta(days=n) for n in range((LAST - FIRST).days + 1)) if nq.kind(d) != "closed"]
    for m in nq.MARKETS:
        G = {k: np.full((len(every), 78), np.nan) for k in ("o", "h", "l", "c", "v", "p", "o1")}
        one = {k: np.full(len(every), np.nan) for k in ("o16", "o1601", "c14", "c15", "c1530", "c1545", "c16")}
        jump = np.array([ROLL[m] if d == date(2026, 12, 15) else 0.0 for d in every])
        for i, d in enumerate(every):
            if d not in made:
                continue
            b = made[d][m].to_numpy()
            five = b[:390].reshape(78, 5, 5)
            G["o"][i], G["h"][i], G["l"][i], G["c"][i] = five[:, 0, 0], five[:, :, 1].max(1), five[:, :, 2].min(1), five[:, -1, 3]
            G["v"][i], G["p"][i], G["o1"][i] = five[:, :, 4].sum(1), (five[:, :, 1:4].mean(2) * five[:, :, 4]).sum(1), five[:, 1, 0]
            one["o16"][i], one["o1601"][i] = b[390, 0], b[391, 0]
            for k, minute in (("c14", 839), ("c15", 899), ("c1530", 929), ("c1545", 944), ("c16", 959)):
                one[k][i] = b[minute - 570, 3]
        np.savez(tmp_path / f"data/{m}.npz", days=np.array(every, "datetime64[ns]"), full=np.array([d in made for d in every]), jump=jump, **G, **one)
    yield rb
    sys.modules.pop("rebuild", None)
    if saved:
        sys.modules["rebuild"] = saved


RB = {"2026-12-18": {m: ["2026-12-15", j] for m, j in ROLL.items()}}


@pytest.mark.parametrize("late", [0, 1])
def test_every_piece_is_the_reviewers(made, played, review, late):
    S, days, L = played[late], list(played[late]), {"rolls": RB}
    seen = dict.fromkeys(("band", "fade", "orb", "night"), 0)
    for m, k in nq.MARKETS.items():
        his, pos = review.pieces(m, minute=bool(late), late_night=bool(late))
        for i in range(nq.LOOK, len(days)):
            d, s = days[i], S[days[i]][m]
            jump, before = (nq.jumps(L, x, S.__getitem__)[m] for x in (d, days[i - 1]))
            t, row = nq.day_trades(s, [S[x][m] for x in days[i - nq.LOOK:i]], jump, before), his.iloc[i]
            assert t["z"] == pytest.approx(row["z"], abs=1e-12)
            for p in ("band", "fade"):
                assert t[p] == pytest.approx(pos[p][i, :78], abs=1e-12)
                assert nq.points(t[p], s.fill, k.cost) / s.open == pytest.approx(row[p], abs=1e-12)
                seen[p] += t[p].any()
            y, held = S[days[i - 1]][m], next(nq.walk(days[i - 1], 1)) == d
            night = y.share * held * (s.open / math.exp(jump) / y.night - 1 - 2 * k.cost / y.night)
            assert night == pytest.approx(row["night"], abs=1e-12)
            side, entry, out = s.orb
            b = made[d][m]
            early = b["low"].iloc[5] <= b["low"].iloc[:5].min() if side > 0 else b["high"].iloc[5] >= b["high"].iloc[:5].max()
            if not late or not early:  # he counts a stop touched at 09:35, before the entry of 09:36; the next test has that case
                assert (side * (out - entry) - 2 * k.cost * abs(side)) / s.open == pytest.approx(row["orb"], abs=1e-12)
            seen["orb"], seen["night"] = seen["orb"] + bool(side), seen["night"] + bool(y.share * held)
    assert min(seen.values()) >= 3, seen


def test_the_opening_range_stop_counts_from_the_minute_of_the_entry(made):
    b = made[date(2026, 11, 3)]["NQ"].copy()
    b[["open", "high", "low", "close"]] = 25_000.0
    b.iloc[4] = [25_000, 25_100, 25_000, 25_100, 1]         # the first bar: up 100 points on its last minute
    b.iloc[5:, :4] = 25_100.0
    b.iloc[5, 2] = 24_900.0                                 # 09:35 trades under the stop at 25,000, nobody is in yet
    assert nq.session(b).orb == (1, 25_100.0, 25_100.0)
    assert nq.session(b, late=0).orb == (1, 25_100.0, 25_000.0)
    b.iloc[30, :4] = [24_980.0, 24_990.0, 24_950.0, 24_980.0]  # opens under the stop: filled there, not at the stop
    assert nq.session(b).orb == (1, 25_100.0, 24_980.0)


def test_the_calendar_of_the_futures():
    assert [nq.kind(date(2026, 12, d)) for d in (23, 24, 25, 26, 28, 31)] == ["full", "half", "closed", "closed", "full", "full"]
    assert [nq.kind(date(2027, *d)) for d in ((1, 1), (1, 18), (3, 26), (7, 5), (11, 25), (11, 26), (12, 24))] == [
        "closed", "half", "closed", "half", "half", "half", "closed"]
    assert nq.kind(date(2025, 1, 9)) == "closed"  # a state funeral, added by hand
    assert nq.expiry(date(2026, 12, 15)) == date(2026, 12, 18) and not nq.expiry(date(2026, 12, 17)) and not nq.expiry(date(2026, 11, 17))


def test_a_missing_minute_is_an_error_and_never_no_trade(made, monkeypatch, tmp_path):
    day = date(2026, 11, 3)
    soon, later = nq.first_try(day) + 60, nq.first_try(day) + 5 * 86_400
    monkeypatch.setattr(nq, "CACHE", tmp_path)
    b = dict(made[day])
    monkeypatch.setattr(nq, "fetch", lambda m, d: b[m])
    b["ES"] = made[day]["ES"].drop(made[day]["ES"].index[200])
    with pytest.raises(RuntimeError, match="1 ES minutes of 2026-11-03 are missing at LSE, the first at 12:50"):
        nq.session_bars(day, soon)
    assert not list(tmp_path.iterdir())  # nothing half done is kept
    assert len(nq.session_bars(day, later)["ES"]) == 394  # four days on it was a halt: priced at the last trade
    (tmp_path / f"{day}.parquet").unlink()
    for gone in (slice(100, 121), slice(391, 392), slice(389, 390)):  # over 20 minutes, the night's price, the last minute: never
        b["ES"] = made[day]["ES"].drop(made[day]["ES"].index[gone])
        with pytest.raises(RuntimeError, match="missing"):
            nq.session_bars(day, later)
    b["ES"] = made[day]["ES"].assign(low=0.0)
    with pytest.raises(RuntimeError, match="price of zero"):
        nq.session_bars(day, later)


def cash(S) -> dict[str, pd.Series]:
    """The indexes: the future's close without the contract change."""
    old = date(2026, 12, 15)
    return {k.cash: pd.Series({pd.Timestamp(d): x[m].close[-1] * math.exp(-0.002 - ROLL[m] * (d >= old)) for d, x in S.items()}).to_frame("close")
            for m, k in nq.MARKETS.items()}


def test_the_contract_change_is_found_and_is_no_profit(played):
    S, friday = played[1], date(2026, 12, 18)
    index = {s: f["close"] for s, f in cash(S).items()}
    got = nq.find_roll(friday, S.__getitem__, index)
    assert {m: d for m, (d, _) in got.items()} == dict.fromkeys(ROLL, "2026-12-15")
    assert {m: j for m, (_, j) in got.items()} == pytest.approx(ROLL, abs=1e-9)
    with pytest.raises(RuntimeError, match="no \\^NDX close"):
        nq.find_roll(friday, S.__getitem__, index | {"^NDX": index["^NDX"].drop(pd.Timestamp("2026-12-16"))})
    same = pd.Series({pd.Timestamp(d): x["NQ"].close[-1] for d, x in S.items()})  # the change did not come by Wednesday
    with pytest.raises(RuntimeError, match="no clear NQ contract change"):
        nq.find_roll(friday, S.__getitem__, index | {"^NDX": same})


@pytest.fixture
def desk(made, played, monkeypatch, tmp_path):
    monkeypatch.setattr(bot, "_dir", lambda market="crypto": tmp_path)
    monkeypatch.setattr(bot, "settings", lambda market="crypto": {"running": True})
    monkeypatch.setattr(bot, "lid_closed", lambda: False)
    monkeypatch.setattr(nq, "CACHE", tmp_path / "bars")
    monkeypatch.setattr(nq, "fetch", lambda m, d: made[d][m])
    monkeypatch.setattr(nq.sb, "yahoo", lambda syms, since: cash(played[1]))

    def run(now: float) -> dict:
        nq.tick(now)
        return json.loads((tmp_path / nq.BOOK.file).read_text(encoding="utf-8"))
    return run


def ny(d: date, hour: int = 8) -> float:
    return datetime(d.year, d.month, d.day, hour, tzinfo=nq.NY).timestamp()


def test_the_real_tick_through_expiry_week_christmas_and_a_missing_january(desk, played, monkeypatch):
    L = desk(ny(date(2026, 12, 9)))
    assert L["last"] == "2026-12-08" and nq.status()["state"] == "running"  # the 9th had not opened: it is the first session
    assert not desk(nq.first_try(date(2026, 12, 9)) - 60)["days"]
    S, eq = played[1], 1e5
    for d in (date(2026, 12, 9), date(2026, 12, 10), date(2026, 12, 11)):
        L = desk(nq.first_try(d))
        assert L["error"] is None and L["last"] == str(d)
    wednesday = nq.first_try(date(2026, 12, 16))
    assert desk(wednesday - 60)["last"] == "2026-12-11"  # the days that may hold the contract change wait for Wednesday
    for _ in range(3):
        L = desk(wednesday)
    assert L["last"] == "2026-12-16" and L["rolls"]["2026-12-18"]["NQ"][0] == "2026-12-15"
    for _ in range(12):
        L = desk(ny(date(2027, 1, 9)))
    assert "2026-12-24" not in {x["day"] for x in L["days"]} and L["last"] == "2026-12-31"  # January's minutes are not here
    assert "KeyError" in L["error"] and L["next_try"] > 0

    # the account by hand: whole contracts on last evening's equity, nights only between neighbouring full sessions
    trades, w = pd.DataFrame(L["trades"]), nq.weights(2026)
    for x, back in zip(L["days"], [None, *L["days"]][:-1], strict=True):
        d = date.fromisoformat(x["day"])
        mine = trades[trades["closed"] == x["day"]]
        assert x["equity"] == pytest.approx(eq + mine["pnl"].sum(), abs=0.1)
        held = mine[mine["piece"] == "night"].set_index("sym")
        for m, k in nq.MARKETS.items():
            p = S[date.fromisoformat(back["day"])][m] if back else None
            n = round(eq / (p.close[-1] * k.dollars) * w[f"night_{m}"] * p.share) if back and next(nq.walk(date.fromisoformat(back["day"]), 1)) == d else 0
            assert (held["qty"].get(k.sym, 0) == n) if n else k.sym not in held.index
            if n:
                out = S[d][m].open / math.exp(ROLL[m] if d == date(2026, 12, 15) else 0)
                assert held["pnl"][k.sym] == pytest.approx(n * k.dollars * (out - p.night - 2 * k.cost), abs=0.01)
        eq = x["equity"]
    assert (trades["qty"] % 1 == 0).all() and set(trades["piece"]) == {"night", "band", "fade"}  # 0.3 of a contract rounds to no opening range
    s = nq.status()
    assert s["closed"] == len(trades) and s["equity"] == L["days"][-1]["equity"] and s["halt_pct"] == 15 and json.dumps(s)

    monkeypatch.setitem(nq.config()["weights"], "2027", None)
    with pytest.raises(RuntimeError, match="no weights chosen for 2027"):
        nq.weights(2027)


def test_the_stop_rule_ends_the_account_flat(played):
    L = nq.BLANK | {"equity": 86_000.0, "peak": 120_000.0, "rolls": RB, "positions": {}, "trades": [], "days": []}
    nq.play(L, date(2026, 12, 10), played[1].__getitem__)
    assert L["killed"] == "2026-12-10" and not L["positions"] and not L["orders"]


def test_the_weights_of_both_years_are_whole():
    for y in (2026, 2027):
        w = nq.weights(y)
        assert w["band_NQ"] + w["band_ES"] + w["orb_NQ"] + w["orb_ES"] == pytest.approx(1, abs=1e-5)
        assert w["night_NQ"] + w["night_ES"] == pytest.approx(1, abs=1e-5) and w["fade_NQ"] + w["fade_ES"] == 1
