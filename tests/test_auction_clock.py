"""Auction Clock on paper: the reviewer's weights and returns of 2026, the rule by hand, the schedule's guards, and the real tick()."""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
import pytest

from lemma.forwardtest import auction_clock as ac
from lemma.forwardtest import bot

FIX = json.loads((Path(__file__).parent / "fixtures/round21/auction_clock.json").read_text(encoding="utf-8"))
DAYS = pd.DataFrame(FIX["days"]).assign(date=lambda d: pd.to_datetime(d["date"])).set_index("date")
AUCTIONS = FIX["auctions"]


def xml(start: str, end: str, rows: list) -> bytes:
    one = ("<AuctionCalendarDate><SecurityTermWeekYear>{}-Year</SecurityTermWeekYear><TIPS>{}</TIPS><AnnouncementDate>{}</AnnouncementDate>"
           "<AuctionDate>{}</AuctionDate></AuctionCalendarDate>")
    body = "".join(one.format(y, "Y" if t else "N", n, a) for n, a, y, t in rows if start <= a <= end)
    body += "<AuctionCalendarDate><HolidayName>New Year</HolidayName><HolidayDate>2026-01-01</HolidayDate></AuctionCalendarDate>"
    return f"<AuctionCalendar><StartDate>{start}</StartDate><EndDate>{end}</EndDate>{body}</AuctionCalendar>".encode()


def evening(day: str, hour: int = 19) -> float:
    return datetime.fromisoformat(f"{day}T{hour}:00").replace(tzinfo=ZoneInfo("America/New_York")).timestamp()


def bars() -> dict[str, pd.DataFrame]:
    """TLT with a flat session before the year, and the bill rate that gives the reviewer's interest."""
    first = pd.Timestamp("2025-12-31")
    x = DAYS[["close", "div", "prev"]].copy()
    x.loc[first] = [DAYS["prev"].iloc[0], 0.0, DAYS["prev"].iloc[0]]
    x = x.sort_index().assign(open=lambda d: d["close"], high=lambda d: d["close"], low=lambda d: d["close"], volume=1e6, split=0.0)
    gap = pd.Series(x.index, x.index).diff().dt.days
    a_year = DAYS["bill"].reindex(x.index) * 360 / gap
    rate = (100 * a_year / (1 + a_year * 91 / 360)).shift(-1).ffill()  # the quote known the evening before
    return {"TLT": x, "^IRX": pd.DataFrame({"close": rate})}


def test_every_weight_of_2026_is_the_reviewers():
    mine = [ac.target(d, AUCTIONS)[0] for d in DAYS.index]
    assert mine == pytest.approx(DAYS["weight"].tolist(), abs=1e-6)
    sold = [a for _, a, _, tips in AUCTIONS if not tips and "2026-01-01" <= a <= "2026-12-21"]
    assert len(sold) > 30 and all(DAYS["weight"][a] == -1 for a in sold)  # every version is short on the day of a plain auction


def test_a_year_of_the_account_earns_what_the_reviewer_got():
    b, L = bars(), ac.BLANK | {"cash": 1e5, "equity": 1e5, "peak": 1e5, "positions": {}, "trades": [], "days": [], "orders": []}
    L["plan"] = {"to": DAYS["weight"].iloc[0]}
    days = b["TLT"].index
    for i, d in enumerate(days):
        n = (d - days[i - 1]).days if i else 1
        rate = b["^IRX"]["close"].iloc[i - 1] if i else 0.0
        if i:
            L["plan"] = {"to": ac.target(days[i + 1], AUCTIONS)[0]} if i + 1 < len(days) else None
        ac.play(L, b["TLT"].loc[d], ac.interest(rate, n), str(d.date()))
    mine = np.array([x["equity"] for x in L["days"]][1:]) / 1e5
    lab = (1 + DAYS["ret"]).cumprod().to_numpy()
    assert mine[-1] == pytest.approx(lab[-1], abs=5e-4)
    assert np.abs(mine / lab - 1).max() < 2e-3  # the fee of a turn is booked at its close here, a day later there
    assert sum(t["side"] == "short" for t in L["trades"]) > 10


def test_the_rule_by_hand():
    s = ac.uf.sessions()
    days = s[(s >= "2026-01-01") & (s <= "2026-02-28")]
    sold = [["2026-01-08", "2026-01-13", 10, False], ["2026-01-15", "2026-01-22", 10, True]]
    w = pd.DataFrame(ac.weights(days, sold, [[4, 3, 0, 0, 0], [2, 0, 2, 0, 1], [2, 0, 2, 1, 1]]).T, days)
    plain, linked, refunding = (w[c][w[c] != 0] for c in w)
    # announced on Thursday the 8th: the first close to sell at is that evening, although 4 sessions before would be the 7th
    assert plain.to_dict() == {pd.Timestamp(f"2026-01-{d}"): v for d, v in ((9, -1), (12, -1), (13, -1), (14, 1), (15, 1), (16, 1))}
    assert [str(d.date())[5:] for d in linked[linked < 0].index] == ["01-09", "01-12", "01-13", "01-20", "01-21", "01-22"]
    assert [str(d.date())[5:] for d in linked[linked > 0].index] == ["01-29", "01-30", "02-26", "02-27"]
    assert [str(d.date())[5:] for d in refunding[refunding > 0].index] == ["02-26", "02-27"]


@pytest.fixture
def desk(monkeypatch, tmp_path):
    monkeypatch.setattr(bot, "_dir", lambda market="crypto": tmp_path)
    monkeypatch.setattr(bot, "settings", lambda market="crypto": {"running": True})
    monkeypatch.setattr(bot, "lid_closed", lambda: False)
    monkeypatch.setattr(ac, "CACHE", tmp_path / "schedule.json")
    monkeypatch.setattr(ac, "_download", lambda: xml("2025-11-05", "2026-05-01", AUCTIONS))
    monkeypatch.setattr(ac.sb, "yahoo", lambda syms, start: bars())

    def run(now: float) -> dict:
        ac.tick(now)
        return json.loads((tmp_path / ac.CLOCK.file).read_text(encoding="utf-8"))
    return run


def test_the_schedule_is_kept_checked_and_never_guessed(desk, monkeypatch):
    now = evening("2026-01-05")
    got = ac.schedule(now)
    assert got["rows"][0][1] >= "2025-11-05" and ["2026-01-08", "2026-01-13", 30, False] in got["rows"]

    def down():
        raise OSError("site down")
    monkeypatch.setattr(ac, "_download", down)
    assert ac.schedule(now + 3 * 86_400) == got  # the saved copy serves a week
    with pytest.raises(OSError):
        ac.schedule(now + 8 * 86_400)
    monkeypatch.setattr(ac, "_download", lambda: xml("2026-02-04", "2026-07-31", AUCTIONS))
    later = ac.schedule(evening("2026-02-05"))
    assert later["since"] == "2025-11-05" and ["2026-01-08", "2026-01-13", 30, False] in later["rows"]  # the older auctions stay
    for start, end, day in (("2026-02-04", "2026-07-31", "2026-07-06"), ("2026-02-04", "2026-07-31", "2026-05-29"),
                            ("2026-02-04", "2026-07-31", "2026-02-06")):  # ends too soon, too old, starts too late
        with pytest.raises(RuntimeError):
            ac.check(ac.parse(xml(start, end, AUCTIONS)) | {"since": start}, pd.Timestamp(day))


def test_tick_sells_short_into_the_auction_and_turns_after_it(desk):
    L = desk(evening("2025-12-31"))
    assert L["error"] is None and L["plan"]["at"] == "2026-01-02" and L["plan"]["for"] == "2026-01-05" and not L["days"]
    for d in DAYS.index[DAYS.index <= "2026-01-14"]:
        L = desk(evening(str(d.date())))
        assert L["error"] is None and L["last"] == str(d.date())
        to = L["plan"]["to"]
        assert to == pytest.approx(DAYS["weight"][ac.uf.after(d, 2)])
        if d == pd.Timestamp("2026-01-12"):  # the night before the 30-year auction
            assert L["positions"]["TLT"]["weight"] == pytest.approx(-1, abs=0.02) and ac.status()["positions"][0]["side"] == "short"
            assert L["cash"] > 1.9e5 and L["days"][-1]["invested"] < -0.98
    assert L["positions"]["TLT"]["qty"] > 0 and L["trades"][-1]["side"] == "short" and L["late"] == 0
    assert desk(evening("2026-01-14", 21)) == L  # nothing is due twice


def test_too_late_for_the_close_means_no_order_and_a_year_without_a_choice_stops(desk, monkeypatch):
    L = desk(evening("2026-01-02", 19) + 2 * 86_400 + 68_000)  # Monday the 5th, 13:53
    assert L["late"] == 0 and L["plan"]["at"] == "2026-01-05"
    L = desk(evening("2026-01-06", 15) + 3000)  # Tuesday the 6th, 15:50: under 15 minutes to the close
    assert L["late"] == 1 and L["plan"] is None and not L["orders"]
    monkeypatch.setattr(ac, "config", lambda: {"picks": {}})
    L = desk(evening("2026-01-06"))
    assert "no versions chosen for 2026" in L["error"] and L["last"] == "2026-01-05"
