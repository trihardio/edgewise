"""Cascade Rebound on paper (forwardtest/cascade_rebound.py) against the reviewer's rebuild in round19/review_events."""
import json

import numpy as np
import pytest

from edgewise.forwardtest import bot
from edgewise.forwardtest import cascade_rebound as cr

FIX = np.load(bot.ROOT / "tests/fixtures/round19/cascade_rebound.npz")
META = json.loads(str(FIX["meta"]))
HOUR = 3_600


@pytest.fixture
def paper(tmp_path, monkeypatch):
    """The account on the hourly bars of one fixture. `at(hour)` looks 20 seconds after that hour, or `late` seconds."""
    w = {"calls": 0, "down": False}

    def use(m):
        w.update(m, **{k: FIX[f"{m['key']}|{k}"].astype(float) for k in ("open", "close", "fund", "traded")})
        w["col"] = {s: i for i, s in enumerate(m["syms"])}

    def hourly(sym, bars):
        w["calls"] += 1
        if sym not in w["col"] or w["down"]:
            raise OSError("no such coin")
        j, hour = w["col"][sym], w["hour"]
        return [[h * HOUR * 1000, 0, 0, 0, w["close" if h < hour else "open"][h - w["first"], j], 0, 0,
                 w["traded"][h - w["first"], j]] for h in range(hour + 1 - bars, hour + 1) if h >= w["first"]]

    def prices():
        row = w["open"][w["hour"] - w["first"]]
        return {s: row[j] for s, j in w["col"].items() if np.isfinite(row[j])}

    def paid(held, since, now):
        return {s: [{"fundingTime": h * HOUR * 1000, "fundingRate": w["fund"][h - w["first"], w["col"][s]],
                     "markPrice": w["close"][h - 1 - w["first"], w["col"][s]]}
                    for h in range(int(since // HOUR) + 1, int(now // HOUR) + 1)] for s in held}

    def at(hour, late=20):
        w["hour"] = hour
        cr.tick(hour * HOUR + late)
        return bot._read(cr.FILE, {})

    monkeypatch.setattr(bot, "DIR", tmp_path)
    monkeypatch.setattr(bot, "settings", lambda *a: {"running": True})
    monkeypatch.setattr(bot, "lid_closed", lambda: False)
    monkeypatch.setattr(cr, "pick", lambda now: cr.PICKS["2026"])
    monkeypatch.setattr(cr, "ranks", lambda m: w["names"][m])
    monkeypatch.setattr(cr, "hourly", hourly)
    monkeypatch.setattr(cr.fb, "prices", prices)
    monkeypatch.setattr(cr.fb, "paid", paid)
    w["use"], w["at"] = use, at
    return w


@pytest.mark.parametrize("m", META, ids=lambda m: m["key"])
def test_the_reviewers_baskets_come_out_again(paper, m):
    """Same signal hour, same fall, same coins, same result after costs and funding, on real bars."""
    paper["use"](m)
    for hour in range(m["signal"] - 2, m["signal"] + 1):
        assert paper["at"](hour)["basket"] is None
    L = paper["at"](m["signal"] + 1)
    assert L["basket"]["coins"] == m["coins"] == len(L["positions"])
    assert L["basket"]["fall_pct"] == pytest.approx(100 * m["fall"], abs=0.006)
    for hour in range(m["signal"] + 2, m["signal"] + 26):
        assert not L["trades"]
        L = paper["at"](hour)
    # the research takes both sides' cost from the first dollar, the account from the dollars traded
    assert L["trades"][0]["ret_pct"] / 100 == pytest.approx(m["want"], abs=5e-4)
    assert L["positions"] == {} and L["missed"] == [] and L["free"] == m["signal"] + 25
    assert sum(L["coins"].values()) == pytest.approx(L["equity"] - 100_000)
    assert sum(d["price"] + d["funding"] - d["cost"] for d in L["days"]) == pytest.approx(L["equity"] - 100_000, abs=0.1)
    s = cr.status()
    assert s["closed"] == 1 and s["tier"] == "MOONSHOT" and s["state"] == "running" and s["equity"] == round(L["equity"], 2)


def test_one_cheap_look_an_hour_and_nothing_at_the_hour_itself(paper):
    m = META[1]
    paper["use"](m)
    assert paper["at"](m["signal"] - 2, late=2) == {}
    paper["at"](m["signal"] - 2)
    calls = paper["calls"]
    paper["at"](m["signal"] - 2, late=3_000)
    assert paper["calls"] == calls <= 200


def test_a_signal_slept_through_is_missed_and_blocks_its_day(paper):
    m = META[1]
    paper["use"](m)
    paper["at"](m["signal"] - 2)
    L = paper["at"](m["signal"] + 2)  # an hour and 20 seconds late
    assert L["positions"] == {} and L["basket"] is None
    assert [x["t"] for x in L["missed"]] == [(m["signal"] + 1) * HOUR] and L["free"] == m["signal"] + 25


def test_a_failed_read_changes_nothing_and_is_tried_again(paper):
    m = META[1]
    paper["use"](m)
    before = paper["at"](m["signal"])
    paper["down"] = True
    L = paper["at"](m["signal"] + 1)
    assert "last hour's bar" in L["error"] and L["seen"] == before["seen"] and L["days"] == before["days"]
    paper["down"] = False
    L = paper["at"](m["signal"] + 1, late=600)
    assert L["error"] is None and L["basket"]["late_min"] == 10


def test_the_stop_rule_sells_and_stops(paper):
    m = META[0]
    paper["use"](m)
    for hour in (m["signal"], m["signal"] + 1):
        L = paper["at"](hour)
    bot._write(cr.FILE, L | {"peak": 200_000.0})
    L = paper["at"](m["signal"] + 2)
    assert L["killed"] and L["positions"] == {} and L["trades"][0]["why"] == "stop rule"
    assert cr.status()["state"] == "killed" and paper["at"](m["signal"] + 3) == L


def test_every_year_has_its_version():
    assert cr.pick(1_797_897_600) == cr.PICKS["2026"] == cr.PICKS["2027"] == cr.pick(1_797_897_600 + 800 * 86_400)
