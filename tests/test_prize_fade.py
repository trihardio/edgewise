"""Prize Fade on paper (forwardtest/prize_fade.py) against the reviewer's rebuild: the prizes of three real weeks of October 2026."""
import copy

import pytest
from test_upgrade_fade import HOUR, META, compare, desk, replay  # noqa: F401 - desk is a fixture

from lemma.forwardtest import bot
from lemma.forwardtest import event_notices as en
from lemma.forwardtest import prize_fade as pf
from lemma.forwardtest import upgrade_fade as uf


@pytest.mark.parametrize("year", ["2026", "2027"])
def test_the_reviewers_trades_come_out_again(desk, monkeypatch, year):  # noqa: F811
    monkeypatch.setitem(uf.PICKS, "prize", {"2026": uf.PICKS["prize"][year]})
    replay(desk, pf.tick, "prize")
    L = bot._read(pf.FILE, {})
    compare(L, META["want"][f"prize|{year}"])
    assert any(t["symbol"].startswith("BYBIT:") for t in L["trades"]) or year == "2026"
    s = pf.status()
    assert s["tier"] == "MOONSHOT" and s["tested"]["year_2026_pct"] < 0 and "2026" in s["note"] and not bot._read(uf.UPGRADE.file, {})


def test_a_start_counts_from_its_notice_and_a_late_mac_enters_late_or_not_at_all(desk):  # noqa: F811
    """A prize that began before its notice starts with the notice. Up to 6 hours late it is entered, after that it is missed."""
    n = next(n for n in desk.store["notices"].values() if n["ven"] == "bybit" and any(e["kind"] == "start" for e in en.events(
        {"names": META["names"], "notices": {n["key"]: n}}, "prize")))
    n = copy.deepcopy(n)
    start = n["versions"][0]["start"]
    n["rel"] = start + 5 * HOUR + 60
    desk.store["notices"] = {n["key"]: n}
    e = [e for e in en.events(desk.store, "prize") if e["kind"] == "start"]
    assert e and all(x["t"] == n["rel"] for x in e) and e[0]["hour"] * HOUR >= n["rel"]
    n["rel"] = start + 25 * HOUR                                               # a day late: no longer a start
    assert not [e for e in en.events(desk.store, "prize") if e["kind"] == "start"]


def test_a_late_mac(desk):  # noqa: F811
    e = [e for e in en.events(desk.store, "prize") if e["kind"] == "end" and e["hour"] >= META["a"] + 8]
    want = {r[0]: r[1] for rows in META["want"]["prize|2026"].values() for r in rows}
    one = next(x for x in e if want.get(f"{x['coin']}USDT") == x["hour"])
    for late, lots in ((6, True), (7, False)):
        (bot.DIR / pf.FILE).unlink(missing_ok=True)
        desk.now = (one["hour"] - 8) * HOUR + 30
        pf.tick(desk.now)
        desk.now = (one["hour"] + late) * HOUR + 30
        pf.tick(desk.now)
        L = bot._read(pf.FILE, {})
        assert any(p["coin"] == one["coin"] for p in L["lots"]) == lots
        assert any(m["coin"] == one["coin"] and "late" in m["why"] for m in L["missed"]) != lots
