"""Fix Clock on paper: the module against the reviewer's own code on the same made-up prices, the Tokyo calendar, both clocks, both price sources, holes
and the real tick(). LSE's and Dukascopy's prices may not be passed on, so no real ones are here."""
from __future__ import annotations

import importlib.util
import json
import lzma
import sys
from datetime import date, datetime, timedelta
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from lemma.data import lse
from lemma.forwardtest import bot
from lemma.forwardtest import fix_clock as fc

REVIEW = Path(__file__).resolve().parents[1] / "scripts/research/round23/review_wildcard"
PX = {"EURUSD": 1.07, "GBPUSD": 1.25, "AUDUSD": 0.62, "USDJPY": 161.0}


def span(a: date, b: date) -> list[date]:
    return [a + timedelta(days=n) for n in range((b - a).days + 1)]


def test_calendar():
    days = span(date(2026, 12, 1), date(2027, 1, 31))
    assert [str(d)[5:] for d in days if "up" in fc.pieces(d)] == ["12-04", "12-10", "12-15", "12-18", "12-30", "01-05", "01-08", "01-15", "01-20", "01-25", "01-29"]
    assert [str(d)[5:] for d in days if "shut" in fc.pieces(d)] == ["12-31", "01-11"]
    assert [str(d)[5:] for d in days if "after" in fc.pieces(d)] == ["12-30", "12-31", "01-28", "01-29"]
    assert not fc.pieces(date(2026, 12, 25)) and not fc.pieces(date(2027, 1, 1))  # a pay day and a bank holiday without a market
    with pytest.raises(RuntimeError, match="no holidays for 2028"):
        fc.pieces(date(2028, 1, 5))
    at = datetime(2026, 12, 25, 1, tzinfo=fc.ZoneInfo("UTC")).timestamp()
    assert fc.start(at) == "2026-12-25" and fc.start(at - 3 * 3600) == "2026-12-24"  # 10:00 and 07:00 in Tokyo


def test_the_plan_is_one_position_never_over_the_account():
    rows = [r for r in fc.plan(date(2026, 12, 25)) if r["sym"] == "USDJPY"]
    held = np.cumsum([r["weight"] * (1 if r["side"] == "buy" else -1) for r in rows])
    assert rows[0]["at"].startswith("2026-12-30 08:") and abs(held).max() == pytest.approx(1) and held[-1] == pytest.approx(0, abs=1e-3)
    turn = next(r for r in rows if "09:54" in r["at"])
    assert turn["side"] == "sell" and turn["weight"] == 2  # out of the long and into the short in one order
    assert "2026-12-30 15:59 London" in {r["at"] for r in fc.plan(date(2026, 12, 25))}


@pytest.fixture
def review(monkeypatch, tmp_path):
    """The reviewer's rebuild.py on a made-up index: his bank days are the days with a Nikkei close."""
    data = tmp_path / "scripts/research/round23/review_wildcard/data"
    data.mkdir(parents=True)
    days, rng = pd.bdate_range("2000-12-01", "2026-12-24"), np.random.default_rng(3)
    days[[d.year < 2026 or fc.bank(d.date()) for d in days]].to_series().map(lambda _: 1.0).to_csv(data / "n225.csv")
    pd.Series(1000 * np.exp(np.cumsum(rng.normal(0, 0.012, len(days)))), days).to_csv(data / "gspc.csv")
    monkeypatch.chdir(tmp_path)
    monkeypatch.syspath_prepend(str(REVIEW))
    monkeypatch.setattr(sys, "dont_write_bytecode", True)
    saved = sys.modules.pop("rebuild", None)
    yield importlib.import_module("rebuild")
    sys.modules.pop("rebuild", None)
    if saved:
        sys.modules["rebuild"] = saved


def test_same_returns_as_the_reviewers_code(review):
    rb, rng = review, np.random.default_rng(4)
    table = lambda px, clocks: pd.DataFrame(px * np.exp(np.cumsum(rng.normal(0, 8e-4, (len(rb.days), len(clocks))), axis=1)), rb.days, list(clocks))
    wide = lambda clocks: pd.DataFrame(rng.uniform(2e-5, 1e-4, (len(rb.days), len(clocks))), rb.days, list(clocks))
    P, SP = ({p: make(p) for p in PX} for make in (lambda p: table(PX[p], fc.CLOCKS[fc.LONDON]), lambda p: wide(fc.CLOCKS[fc.LONDON])))
    tokyo, sp = table(161.0, fc.CLOCKS[fc.TOKYO]), wide(fc.CLOCKS[fc.TOKYO])
    month = rb.mtd()
    L, S, H = rb.legs(tokyo, sp, sp)
    A, B = rb.monthend(P, SP, month)
    V = {"up": L["all"], "down": S["all"], "shut": H, "before": A, "after": B}
    want = sum(V[p][[tuple(c) for c in pick]].fillna(0).mean(axis=1) for p, pick in fc.of_year("picks", 2026).items())
    seen = set()
    for d in rb.days[(rb.days > "2026-01-01") & (rb.days < "2026-12-01")]:  # his table stops on 24 December, so his last days of December are others
        got = 0.0
        for leg in fc.legs(d.date(), month[d], turn=None):
            px, wd = (tokyo, sp) if leg.zone == fc.TOKYO else (P[leg.pair], SP[leg.pair])
            got += fc.fill(leg, {t: [px.at[d, t], wd.at[d, t]] for t in px})[2]
            seen.add(leg.piece)
        assert got == pytest.approx(want[d], abs=3e-6), d  # averaging prices instead of versions: under 0.03 basis points
    assert seen == set(fc.of_year("picks", 2026))


def test_january_counts_the_days_after_the_reviewers_table(review):
    """His table stops on 24 December: 30 and 31 December are new rows, and top() needs its calendar to reach them."""
    spec = importlib.util.spec_from_file_location("wire_fix_clock", REVIEW.parent / "wire_fix_clock.py")
    wire = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(wire)
    V = {k: pd.DataFrame(0.0, review.days, pd.MultiIndex.from_tuples([("a", "x"), ("b", "y")])) for k in "LSHAB"}
    V["L"].loc[pd.Timestamp("2026-12-30"), ("b", "y")] = 0.01  # the only profit there is
    before = review.days, review.yr
    picks = wire.choose(V, [date(2026, 12, 30), date(2026, 12, 31)])
    assert picks[2027] == {"up": [["b", "y"]], "down": [], "shut": [], "before": [], "after": []} and picks[2026]["up"] == []
    assert (review.days, review.yr) == before  # replay() goes on with his own calendar


def candles(day: date, price: float, scale: float, quiet: tuple[int, ...] = ()) -> bytes:
    a = np.zeros(1440, fc.CANDLE)
    a["t"], a["volume"] = np.arange(1440) * 60, 1
    for k in ("open", "close", "low", "high"):
        a[k] = np.round((price + np.arange(1440) * 1e-3) * scale)
    a["volume"][list(quiet)] = 0
    return lzma.compress(a.tobytes(), format=lzma.FORMAT_ALONE)


@pytest.mark.parametrize(("day", "zone", "first"), [(date(2026, 12, 30), fc.TOKYO, "2026-12-29T23:00:00Z"), (date(2026, 7, 31), fc.LONDON, "2026-07-31T09:00:00Z"),
                                                    (date(2026, 12, 31), fc.LONDON, "2026-12-31T10:00:00Z")])
def test_prices_from_both_sources(monkeypatch, tmp_path, day, zone, first):
    calls, off = [], {"ask": 0.004}

    def rows(sym, tf, start, end, limit, market):
        assert (sym, tf, start, market) == ("USD_JPY", "1m", first, "forex")
        t = pd.date_range(start, end, freq="1min", inclusive="left")
        t = t[~t.strftime("%H:%M").isin(["00:55"])]  # one bar is missing at 09:55 Tokyo: the next one counts
        return [{"timestamp": x.strftime("%Y-%m-%dT%H:%M:%SZ"), "open": 160 + (x.hour * 60 + x.minute) * 1e-3 - 0.002} for x in t]

    def get(url, headers, timeout):
        calls.append(url)
        assert f"/USDJPY/{day.year}/{day.month - 1:02d}/" in url and headers["User-Agent"] == "paper-research-reader"
        if len(calls) == 2:
            return SimpleNamespace(status_code=503, content=b"no server")
        return SimpleNamespace(status_code=200, content=candles(day, 160.0 + off["ask"] * ("ASK" in url), 1e3))

    monkeypatch.setattr(fc, "CACHE", tmp_path)
    monkeypatch.setattr(lse, "_cached", lambda key, ttl, ask: ask())
    monkeypatch.setattr(lse, "client", lambda: SimpleNamespace(candles=rows))
    monkeypatch.setattr(fc.httpx, "get", get)
    with pytest.raises(RuntimeError, match="answer 503"):
        fc.fetch("USDJPY", zone, day)
    q = fc.fetch("USDJPY", zone, day)
    n = 4 if zone == fc.TOKYO else 2  # a Tokyo morning lies in two UTC days
    assert len(calls) == n + 1 and set(q) == set(fc.CLOCKS[zone])  # the file it had was not asked for again
    minute = pd.Timestamp(f"{day} {'09:55' if zone == fc.TOKYO else '15:59'}", tz=zone).tz_convert("UTC")
    x = minute.hour * 60 + minute.minute + (zone == fc.TOKYO)
    got = q["09:55" if zone == fc.TOKYO else "15:59"]
    assert got[0] == pytest.approx(160 + x * 1e-3 - 0.002) and got[1] == pytest.approx(0.004 / 160, rel=0.02)

    for f in tmp_path.glob("*.bi5"):
        f.unlink()
    off["ask"] = 0.9  # a spread of half a percent is a fault, not a price
    with pytest.raises(RuntimeError, match="Dukascopy"):
        fc.fetch("USDJPY", zone, day)


@pytest.fixture
def desk(monkeypatch, tmp_path):
    monkeypatch.setattr(bot, "DIR", tmp_path)
    monkeypatch.setattr(fc, "CACHE", tmp_path / "cache")
    monkeypatch.setattr(bot, "settings", lambda: {"running": True})
    monkeypatch.setattr(bot, "lid_closed", lambda: False)

    def run(now: float) -> dict:
        fc.tick(now)
        return json.loads(next(tmp_path.rglob("fix_clock.json")).read_text(encoding="utf-8"))
    return run


def test_the_real_tick_over_new_year(desk, monkeypatch):
    rng, book, broken = np.random.default_rng(6), {}, set()

    def quotes(day, zone):
        if day in broken:
            raise RuntimeError("Dukascopy gave no ASK candles")
        for p in ["USDJPY"] if zone == fc.TOKYO else PX:
            book.setdefault((day, zone), {}).setdefault(p, {t: [PX[p] * (1 + rng.normal(0, 1e-3)), 4e-5] for t in fc.CLOCKS[zone]})
        return book[day, zone]

    closes = pd.DataFrame({"close": 100.0}, pd.bdate_range("2026-11-20", "2027-02-10"))
    closes.loc["2026-12-29":, "close"] = 103.0  # December is 3% up
    monkeypatch.setattr(fc.sb, "yahoo", lambda syms, start: {"^GSPC": closes})
    monkeypatch.setattr(fc, "quotes", quotes)
    monkeypatch.setitem(fc.config()["holidays"], "2028", ["2028-01-03"])

    L = desk(datetime(2026, 12, 25, 1, 30, tzinfo=fc.ZoneInfo("UTC")).timestamp())
    assert L["last"] == "2026-12-25" and L["orders"] and fc.status()["state"] == "running"
    assert not desk(fc.first_try(date(2026, 12, 28)) - 60)["days"]
    for d in (28, 29):
        L = desk(fc.first_try(date(2026, 12, d)))
    assert L["last"] == "2026-12-29" and L["equity"] == 1e5 and not L["trades"] and not book  # quiet days ask for nothing

    pay, end = date(2026, 12, 30), date(2026, 12, 31)
    broken.add(pay)
    L = desk(fc.first_try(pay))
    assert "Dukascopy" in L["error"] and L["last"] == "2026-12-29" and L["next_try"] == fc.first_try(pay) + fc.RETRY
    broken.clear()
    L = desk(fc.first_try(pay) + fc.RETRY)
    trades = pd.DataFrame(L["trades"])
    assert L["error"] is None and list(trades["piece"]) == ["up", "down"] + ["before"] * 4 + ["after"] * 4
    q = book[pay, fc.TOKYO]["USDJPY"]
    pick = fc.of_year("picks", 2026)["down"]
    out = np.mean([q[b][0] * (1 + 4e-5) for _, b in pick])
    assert trades["entry"][1] == pytest.approx(q["09:54"][0], abs=1e-5)  # it turns at 09:54, not at the minutes it was chosen with
    assert trades["ret_pct"][1] == pytest.approx(-100 * (out / q["09:54"][0] - 1) - 0.006, abs=1e-4)
    assert L["equity"] == pytest.approx(1e5 * (1 + trades["ret_pct"].sum() / 100)) and trades["cost_bp"].iloc[:2].tolist() == pytest.approx([1.0, 1.0])
    sides = trades[trades["piece"] == "before"].set_index("sym")["side"].to_dict()
    assert sides == {"EURUSD": "long", "GBPUSD": "long", "AUDUSD": "long", "USDJPY": "short"}  # shares rose, so the dollar is sold before the fix
    assert L["days"][-1]["spread_bp"]["USDJPY 09:54 Tokyo"] == pytest.approx(0.4) and not L["positions"]

    broken.add(end)  # a week late the first refusal costs nothing; after enough of them the day is passed over and says so
    monkeypatch.setattr(fc, "TRIES", 2)
    late = fc.first_try(end) + 7 * 86_400
    assert [desk(late + n * fc.RETRY)["tries"] for n in range(2)] == [1, 2]
    L = desk(late + 2 * fc.RETRY)
    assert L["last"] == "2026-12-31" and "Dukascopy" in L["days"][-1]["passed_over"] and L["days"][-1]["ret_pct"] == 0 and L["tries"] == 0

    L["last"] = "2028-01-04"  # a pay day of a year without a choice: it stops, however late it is
    bot._write(fc.BOOK.file, L)
    L = desk(datetime(2028, 2, 1, tzinfo=fc.ZoneInfo("UTC")).timestamp())
    assert "no picks for 2028" in L["error"] and L["last"] == "2028-01-04" and json.dumps(fc.status())

    now = L["next_try"]
    for _ in range(4):  # longer than TRIES without the choice of the year, then it is there and the first quote is refused
        now = desk(now)["next_try"]
    monkeypatch.setitem(fc.config()["picks"], "2028", fc.of_year("picks", 2027))
    broken.add(date(2028, 1, 5))
    L = desk(now)
    assert "Dukascopy" in L["error"] and L["last"] == "2028-01-04" and L["tries"] == 1
