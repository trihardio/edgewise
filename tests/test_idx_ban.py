"""Nine books in one account with a do-not-hold list: which stocks are flagged, how a filing is read, and that the real account copies
its shadows. Made-up stocks and filings; the parity with the review is in the round 21 wiring report. No network, no real ledger."""

from __future__ import annotations

import json

import numpy as np
import pandas as pd
import pytest

from lemma.forwardtest import bot, idx_leaders, idx_panel
from lemma.forwardtest import idx_ban as b
from lemma.forwardtest import stock_book as sb

DAYS = pd.bdate_range(end="2026-12-23", periods=300)
FORM = """Nama (sesuai SID) : {who}
Anggota Direksi/Dewan Komisaris : {insider}
Jumlah Saham Sebelum Transaksi : 1.000.000
Jumlah Saham Setelah Transaksi : {after}
Tujuan Transaksi {line} Pemberi Kuasa dan Penerima Kuasa bertanggung jawab
REPORT OF OWNERSHIP Purchase"""
SALE = "Penjualan Tidak Langsung - - - 100.000,00 Saham Biasa 1.200,00 21- Des2026 {why}"


def _filing(line: str = SALE, why: str = "Divestasi", who: str = "SOMEBODY", insider: str = "Ya", after: str = "900.000") -> dict:
    return b.read_filing(FORM.format(who=who, insider=insider, after=after, line=line.format(why=why)))


def test_a_flag_lasts_its_sessions_and_a_year_without_a_list_stops():
    day = lambda back: str(DAYS[-back].date())
    rows = [["dirsell", "AAAA", day(1)], ["dirsell", "BBBB", day(40)], ["dirsell", "CCCC", day(41)], ["join", "DDDD", day(240)],
            ["join", "EEEE", day(241)], ["leave", "FFFF", day(120)], ["leave", "GGGG", day(121)], ["letE", "HHHH", day(100)],
            ["dirsell", "IIII", "2026-12-24"]]
    assert set(b.flagged(rows, DAYS, 2026)) == {"AAAA", "BBBB", "DDDD", "FFFF"}
    assert set(b.flagged(rows, DAYS, 2027)) == {"AAAA", "BBBB", "DDDD", "FFFF", "HHHH"}  # 2027 also reads the letter E
    with pytest.raises(RuntimeError, match="2028"):
        b.flagged(rows, DAYS, 2028)


def test_only_a_directors_real_sale_counts():
    assert b.director_sold(_filing())
    assert b.director_sold(_filing("Penjualan 100.000 lembar"))  # typed only as a sale, no readable trade line: the lab missed these
    assert not b.director_sold(_filing(insider="Tidak"))
    assert not b.director_sold(_filing(who="PT ABC SEKURITAS"))
    assert not b.director_sold(_filing(why="Pencairan repo"))
    assert not b.director_sold(_filing(why="Program MESOP"))
    assert not b.director_sold(_filing(SALE.replace("Penjualan", "Pembelian"), after="1.100.000"))
    with pytest.raises(RuntimeError, match="usual fields"):
        b.read_filing("a scanned page")


def test_new_filings_and_index_changes_are_added_once(monkeypatch):
    flags = {"filings": "2026-12-22T12:00:00", "rows": [], "unread": [], "index": {"day": "2026-12-22", "LQ45": ["OLDS"], "IDX30": ["STAY"]}}
    reply = lambda t, code, name="LK-1.pdf": {"pengumuman": {"TglPengumuman": t, "Kode_Emiten": f"{code} "},
                                              "attachments": [{"FullSavePath": f"https://x/{name}", "OriginalFilename": name}]}
    replies = [reply("2026-12-23T16:30:00", "LATE"), reply("2026-12-23T09:00:00", "SOLD"), reply("2026-12-22T11:00:00", "SEEN"),
               reply("2026-12-23T10:00:00", "TINY"), reply("2026-12-23T10:00:00", "SCAN", "letter.pdf")]
    monkeypatch.setattr(b, "_filings", lambda a, z: replies)
    monkeypatch.setattr(b, "_pdf", lambda url: FORM.format(who="X", insider="Ya", after="900.000", line=SALE.format(why="")))
    monkeypatch.setattr(b.time, "sleep", lambda s: None)
    for _ in range(2):
        b.read_sales(flags, pd.Timestamp("2026-12-23"), {"LATE", "SOLD", "SEEN", "SCAN"})
    assert flags["rows"] == [["dirsell", "SOLD", "2026-12-23"], ["dirsell", "LATE", "2026-12-24"]]
    assert flags["filings"] == "2026-12-23T16:30:00" and flags["unread"] == ["SCAN 2026-12-23"]

    monkeypatch.setattr(b, "INDEX", {"LQ45": (5, "6", 1), "IDX30": (6, "4", 1)})
    blank = "-" * 30
    summary = [{"StockCode": "NEWS", "Remarks": blank[:5] + "6" + blank[6:]}, {"StockCode": "STAY", "Remarks": blank[:6] + "4" + blank[7:]}]
    monkeypatch.setattr(b.data, "_official", lambda kind, d: summary)
    flags["rows"] = []
    b.read_index(flags, DAYS)
    assert flags["rows"] == [["join", "NEWS", "2026-12-23"], ["leave", "OLDS", "2026-12-23"]] and flags["index"]["day"] == "2026-12-23"
    flags["index"]["day"] = "2026-12-22"
    summary.pop()
    with pytest.raises(RuntimeError, match="marks 0 stocks as IDX30"):
        b.read_index(flags, DAYS)
    summary.clear()
    with pytest.raises(RuntimeError, match="not out yet"):
        b.read_index(flags, DAYS)


def test_a_book_sells_a_flagged_stock_and_takes_the_next_name(monkeypatch):
    x = pd.DataFrame({"close": 100.0, "trail": 90.0, "ma100": 80.0, "atr14": 2.0, "value": 1e12, "near": 0.99, "buy": [0.99, 0.98, 0.97, 0.96]},
                     index=["AAAA.JK", "BBBB.JK", "CCCC.JK", "DDDD.JK"])
    monkeypatch.setattr(idx_leaders, "_session", lambda s: x)
    L = {"equity": 1e8, "cash": 9e7, "positions": {"AAAA.JK": {"qty": 1e5, "price": 100.0, "stop": 90.0, "open": 100.0, "paid": 1e7}}, "orders": []}
    ask = lambda ban: {o["sym"][0]: "sell" if "sell" in o else "buy" for o in b._leaders(3, False, DAYS[-1], L, ban)}
    assert ask(set()) == {"B": "buy", "C": "buy"}
    assert ask({"AAAA.JK", "BBBB.JK"}) == {"A": "sell", "C": "buy", "D": "buy"}
    assert x["buy"].notna().all() and (x["ma100"] == 80).all()  # the other books read the same table
    monkeypatch.setattr(b, "_votes", lambda s: ({"AAAA.JK": 0.06, "BBBB.JK": 0.05, "CCCC.JK": 0.05}, dict.fromkeys(x.index, 1e12)))
    monkeypatch.setattr(idx_panel, "load", lambda s: {"close": x[["close"]].T})
    got = {o["sym"][0]: o.get("to", 0) for o in b._vote(DAYS[-1], L, {"AAAA.JK"})}
    assert got == {"A": 0, "B": pytest.approx(0.0625), "C": pytest.approx(0.0625)}  # the freed money, at most a quarter more


@pytest.fixture
def market(monkeypatch, tmp_path):
    """Two small books instead of nine: both hold their best names, the second with a stop. AAAX falls through it on the third day."""
    names = ["AAAX.JK", "BBBX.JK", "CCCX.JK"]
    close = pd.DataFrame(1000.0, DAYS, names)
    full = {k: close.copy() for k in ("open", "high", "low", "close")} | {"volume": close * 0 + 1e8, "div": close * 0, "split": close * 0}
    full["low"].loc[DAYS[-1], "BBBX.JK"] = 850.0
    seen = {"end": DAYS[-3], "flags": {}}
    index = pd.DataFrame({"close": 7000.0}, DAYS)
    cut = lambda f: f.loc[:seen["end"]]
    monkeypatch.setattr(idx_panel, "load", lambda s, sessions=800: {k: cut(f) for k, f in full.items()} | {"index": cut(index)})
    bars = {s: pd.DataFrame({k: f[s] for k, f in full.items()}).assign(prev=1000.0) for s in names}
    monkeypatch.setattr(sb, "yahoo", lambda syms, start: {"^JKSE": cut(index)} | {s: cut(bars[s]) for s in syms if s in bars})
    monkeypatch.setattr(bot, "_dir", lambda market="crypto": tmp_path)
    monkeypatch.setattr(bot, "settings", lambda market="crypto": {"running": True})
    monkeypatch.setattr(bot, "lid_closed", lambda: False)
    monkeypatch.setattr(b, "update", lambda L, s: seen["flags"])

    def best(n: int, stop: float | None, session: pd.Timestamp, L: dict, ban: set[str]) -> list[dict]:
        out = [{"sym": s, "sell": 1.0, "at": "open", "why": "gone"} for s in L["positions"] if s in ban]
        room = n - len(L["positions"]) + len(out)
        new = [s for s in names if s not in ban and s not in L["positions"]][:room]
        return out + [{"sym": s, "buy": 1 / n, "at": "open", "why": "best"} | ({"stop_dist": stop} if stop else {}) for s in new]

    events = b.PARTS["events"]
    monkeypatch.setattr(b, "PARTS", {"leaders10": b.Part(b.PARTS["leaders10"].book, lambda s, L, ban: best(2, None, s, L, ban), "One"),
                                     "events": b.Part(events.book, lambda s, L, ban: best(2, 100.0, s, L, ban), "Two")})
    return seen, tmp_path


def _evening(day: pd.Timestamp) -> float:
    return day.tz_localize(sb.VENUE["idx"]["tz"]).timestamp() + 18 * 3600


def test_the_account_copies_its_shadows_in_whole_lots(market, monkeypatch):
    seen, folder = market
    ledger = lambda book: json.loads((folder / book.file).read_text(encoding="utf-8"))

    def run(day: pd.Timestamp) -> None:
        seen["end"] = day
        monkeypatch.setattr(b.time, "time", lambda: _evening(day))
        b.tick(_evening(day))

    run(DAYS[-3])
    first = ledger(b.BAN)
    assert first["error"] is None and [(o["sym"], o["to"]) for o in first["orders"]] == [("AAAX.JK", 0.5), ("BBBX.JK", 0.5)]
    assert first["fit"] == {"wanted": 2, "fit": 2} and not first["positions"]

    seen["flags"] = {"AAAX": "a director sold (2026-12-22)"}
    run(DAYS[-2])
    L = ledger(b.BAN)
    assert L["error"] is None and L["last"] == str(DAYS[-2].date())
    for s in ("AAAX.JK", "BBBX.JK"):
        wish = sum(p["positions"][s]["qty"] for p in L["parts"].values()) / 2
        assert L["positions"][s]["qty"] % 100 == 0 and abs(L["positions"][s]["qty"] - wish) <= 100  # cash may leave out the last lot
    assert L["equity"] == pytest.approx(sum(p["equity"] for p in L["parts"].values()) / 2, rel=2e-3)

    run(DAYS[-1])
    L, twin = ledger(b.BAN), ledger(b.PLAIN)
    assert L["error"] is None and twin["error"] is None
    assert "AAAX.JK" not in L["positions"] and "CCCX.JK" in L["positions"] and "do not hold" in L["trades"][0]["why"]
    assert "AAAX.JK" in twin["positions"] and "CCCX.JK" not in twin["positions"]
    stopped = L["parts"]["events"]["trades"]                       # only the second book had a stop: half of BBBX goes, at the stop
    assert [t["why"] for t in stopped if t["sym"] == "BBBX.JK"] == ["stop"]
    held = L["positions"]["BBBX.JK"]
    assert held["qty"] == pytest.approx(L["parts"]["leaders10"]["positions"]["BBBX.JK"]["qty"] / 2, abs=100)
    assert held["got"] / 895 == pytest.approx(held["qty"], rel=0.02)
    assert np.isclose(L["equity"], L["cash"] + sum(p["qty"] * p["price"] for p in L["positions"].values()))
    s = b.status()
    assert [x["rule"] for x in s] == ["idx-nine-do-not-hold", "idx-nine-books"] and all(x["tier"] == "MOONSHOT" and x["days"] for x in s)
    assert s[0]["banned"] == seen["flags"] and s[1]["banned"] == {}
