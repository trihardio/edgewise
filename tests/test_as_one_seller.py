"""As-One Seller on paper (forwardtest/as_one_seller.py) against the reviewer's rebuild in round20/review_crypto_regime."""
import json
from datetime import UTC, date, datetime, timedelta
from statistics import NormalDist

import numpy as np
import pandas as pd
import pytest

from lemma.forwardtest import as_one_seller as ao
from lemma.forwardtest import bot

DAY = 86_400
FIX = np.load(bot.ROOT / "tests/fixtures/round20/as_one_seller.npz")
META = json.loads(str(FIX["meta"]))
MEASURES = ao.measures


def start(day):
    return datetime.fromisoformat(day).replace(tzinfo=UTC).timestamp()


class Feed:
    """Deribit and Binance as they stood at 12:00 UTC of a day; the quotes stand just around the mark of the reviewer's smile."""

    def __init__(self):
        self.day, self.gap, self.down, self.calls, self.index = META["days"][0], 1e-9, False, 0, {}

    def api(self, method, **p):
        self.calls += 1
        if self.down:
            raise OSError("no connection")
        assert method == "get_book_summary_by_currency" and p["kind"] == "option"
        coin, cdf = p["currency"], NormalDist().cdf
        spot, forward, end = META["boards"][f"{coin}|{self.day}"]
        years = (start(end) + 8 * 3600 - start(self.day) - 12 * 3600) / DAY / 365
        rows, tag = [], f"{datetime.fromisoformat(end):%d%b%y}".upper().lstrip("0")
        for k, v in zip(FIX[f"{coin}|{self.day}|k"].tolist(), FIX[f"{coin}|{self.day}|v"].tolist(), strict=True):
            s = v * years ** 0.5
            d1 = np.log(forward / k) / s + s / 2
            for cp in (-1, 1):
                mark = float(cp * (cdf(cp * d1) - k / forward * cdf(cp * (d1 - s))))
                rows.append({"instrument_name": f"{coin}-{tag}-{k:.0f}-{'C' if cp > 0 else 'P'}", "mark_iv": 100 * v, "mark_price": mark,
                             "bid_price": mark - self.gap, "ask_price": mark + self.gap, "underlying_price": forward,
                             "estimated_delivery_price": self.index.get(coin, spot), "creation_timestamp": (start(self.day) + 12 * 3600) * 1000})
        return rows

    def dvol(self, coin, now):
        today = datetime.fromtimestamp(now, UTC).date()
        return {d: v for t, v in META["dvol"][coin].items() if today - timedelta(days=366) <= (d := date.fromisoformat(t)) <= today}

    def look(self, day, hour=12.01):
        self.day = day
        ao.tick(start(day) + hour * 3600)
        return bot._read(ao.FILE, {})


@pytest.fixture
def feed(monkeypatch, tmp_path):
    f, rows = Feed(), META["rows"]
    monkeypatch.setattr(bot, "DIR", tmp_path)
    monkeypatch.setattr(bot, "settings", lambda *a: {"running": True})
    monkeypatch.setattr(bot, "lid_closed", lambda: False)
    monkeypatch.setattr(ao, "SEED", {d: v for d, v in rows.items() if d < META["days"][0]})
    monkeypatch.setattr(ao.fb, "coins", list)
    monkeypatch.setattr(ao.fb, "bars", lambda syms, today, days, need: (None, None, None))
    monkeypatch.setattr(ao, "measures", lambda close, qv, days: {d.date().isoformat(): rows[d.date().isoformat()] for d in days})
    monkeypatch.setattr(ao.opt, "_api", f.api)
    monkeypatch.setattr(ao.opt, "dvol08", f.dvol)
    monkeypatch.setattr(ao.opt, "delivery", lambda coin, day, today: META["settle"][f"{coin}|{day}"])
    return f


def test_the_reviewers_autumn_of_2024_comes_out_again(feed):
    """47 days in a row: both keys, every strike and every trade's result after costs."""
    for day in META["days"]:
        L = feed.look(day)
        assert L["error"] is None, L["error"]
        c = L["checks"][-1]
        assert [c["as_one"], c["BTC"], c["ETH"]] == [pytest.approx(x, abs=6e-5) for x in META["key"][day]]
    want = {(coin, kind, day): (ret, legs, end) for coin, day, kind, end, ret, legs in META["want"]}
    open_ = {(p["coin"], p["kind"], datetime.fromtimestamp(p["opened"], UTC).date().isoformat()) for p in L["lots"]}
    got = {(*t["symbol"].split(" ", 1), datetime.fromtimestamp(t["opened"], UTC).date().isoformat()): t for t in L["trades"]}
    assert len(got) > 60 and set(got) | open_ == set(want) and not set(got) & open_
    for k, t in got.items():
        ret, legs, _ = want[k]
        assert t["strikes"] == [f"{'C' if cp > 0 else 'P'}{x:g}{'+' if sign > 0 else '-'}" for cp, x, sign in legs]
        assert t["ret_pct"] / 100 == pytest.approx(ret, abs=2e-6)
    assert L["balance"] + sum(map(ao.worth, L["lots"])) == pytest.approx(L["equity"])
    assert sum(d["price"] - d["cost"] for d in L["days"]) == pytest.approx(L["equity"] - 100_000, abs=0.5)
    s = ao.status()
    assert s["state"] == "running" and s["tier"] == "WIN" and len(s["positions"]) == len(L["lots"]) and s["closed"] == len(got)


def test_how_far_coins_move_as_one():
    """The reviewer's numbers from daily bars, on three days."""
    ix = pd.date_range(META["panel_first"], periods=len(FIX["close"]), tz="UTC")
    close, qv = (pd.DataFrame(FIX[k].astype(float), ix, META["names"]) for k in ("close", "qv"))
    got = MEASURES(close, qv, pd.DatetimeIndex([pd.Timestamp(d, tz="UTC") for d in META["check"]]))
    for d, (corr30, square) in META["check"].items():
        assert got[d] == [pytest.approx(corr30, rel=1e-6), pytest.approx(square, rel=1e-6)]


def test_the_friday_four_to_ten_days_out():
    assert [(ao.expiry(d) - d).days for d in (date(2026, 12, 21) + timedelta(days=i) for i in range(7))] == [4, 10, 9, 8, 7, 6, 5]


ON = next(d for _, d, *_ in META["want"])


def test_a_late_day_is_missed_and_a_failed_read_is_tried_again(feed):
    feed.down = True
    L = feed.look(ON, 12.5)
    assert "no connection" in L["error"] and L["lots"] == [] and L["last"] is None and L["rows"]
    feed.down = False
    assert feed.look(ON, 12.52) == L                             # not before the next try
    L = feed.look(ON, 17)
    assert L["error"] is None and L["lots"] == [] and any("missed" in n for n in L["checks"][-1]["notes"])
    calls = feed.calls
    feed.look(ON, 18)
    assert feed.calls == calls                                   # one look a day


def test_a_wide_quote_is_paid(feed):
    feed.gap = 0.0005
    wide = feed.look(ON)
    legs = [x for p in wide["lots"] for x in p["legs"]]
    assert legs and all(x["fill"] <= x["mark"] - 0.0005 + 1e-12 if x["sign"] < 0 else x["fill"] >= x["mark"] + 0.0005 - 1e-12 for x in legs)


def test_the_stop_rule_buys_everything_back(feed):
    L = feed.look(ON)
    assert L["lots"]
    bot._write(ao.FILE, L | {"peak": 130_000.0})
    L = feed.look(META["days"][META["days"].index(ON) + 1])
    assert L["killed"] and L["lots"] == [] and L["equity"] == pytest.approx(L["balance"]) and ao.status()["state"] == "killed"


def test_the_record_is_whole_and_a_gap_stops_the_book():
    days = pd.date_range(min(ao.SEED), max(ao.SEED))
    assert len(ao.SEED) == len(days) >= ao.YEARS2 + 89 and max(ao.SEED) == "2026-12-21"
    assert ao.together(ao.SEED, date(2026, 12, 21)) == pytest.approx(0.49543, abs=1e-5)  # the review's own state that day
    with pytest.raises(RuntimeError, match="gap"):
        ao.together({d: v for d, v in ao.SEED.items() if d != "2026-11-01"}, date(2026, 12, 21))
