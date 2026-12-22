"""IDX event book: the lab's trades on twelve real stocks, the clock of the exchange's titles, and a whole evening and morning."""

from __future__ import annotations

import copy
import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pytest

from edgewise.forwardtest import bot, idx_panel
from edgewise.forwardtest import idx_events as e
from edgewise.forwardtest import stock_book as sb

FIX = Path(__file__).parent / "fixtures" / "round19" / "idx_events.npz"
WIB = sb.VENUE["idx"]["tz"]


@pytest.fixture(scope="module")
def real() -> tuple[dict[str, pd.DataFrame], dict[str, Any]]:
    z = np.load(FIX)
    days, syms = pd.DatetimeIndex(z["days"].astype("datetime64[ns]")), list(z["syms"])
    return {k: pd.DataFrame(z[k], days, syms) for k in idx_panel.FIELDS}, json.loads(str(z["meta"]))


@pytest.mark.parametrize("splits", [True, False])
def test_trades_the_stocks_of_the_lab_on_the_same_days(real: Any, monkeypatch: pytest.MonkeyPatch, splits: bool) -> None:
    panel, meta = real
    monkeypatch.setattr(e, "cum_dates", lambda months: meta["cum"])
    monkeypatch.setattr(e, "SPLITS", splits)
    monkeypatch.setattr(e, "split_day", lambda feed, code, since: next((d for d in meta["split"].get(code, []) if d >= since), None))
    monkeypatch.setattr(sb, "impossible", lambda *a: False)  # today's price limits do not hold for the start of 2026
    f, D, prev = e.features(panel), panel["close"].index, panel["close"].ffill().shift(1)
    feed = copy.deepcopy(e.BLANK) | {"titles": meta["titles"]}
    L = copy.deepcopy(sb.BLANK) | {"cash": 1e8, "equity": 1e8, "peak": 1e8}
    for d in D[D >= "2026-01-02"]:
        s = D[D.get_loc(d) - 1]
        waiting = [o for o in L["orders"] if o.get("waits")]
        L["orders"] = waiting
        L["orders"] = waiting + e.orders({k: v.loc[:s] for k, v in f.items()}, L, feed, d)
        bars = {n: pd.Series({k: panel[k][n].loc[d] for k in idx_panel.FIELDS} | {"prev": prev[n].loc[d]}) for n in panel["close"]}
        sb.play(e.BOOK, L, {n: b for n, b in bars.items() if np.isfinite(b["close"])}, d.date().isoformat())
        L["killed"] = None
    got = {(t["sym"][:4], t["opened"]): (t["closed"], t["ret_pct"] / 100) for t in L["trades"]}
    want = {(c, a): (b, r) for c, _, a, b, r in meta["trades"]}
    assert len(want) >= 12 and {k for _, k, *_ in meta["trades"]} == {"P", "S", "H"}
    if not splits:  # switched off: no split trade at all
        assert got and not got.keys() & {(c, a) for c, k, a, *_ in meta["trades"] if k == "S"}
        return
    assert got.keys() == want.keys()
    assert {k: v[0] for k, v in got.items()} == {k: v[0] for k, v in want.items()}
    assert max(abs(got[k][1] - want[k][1]) for k in want) < 0.02  # dividends: cash after tax here, reinvested in the lab


def test_the_exchange_clock() -> None:
    day = lambda t: str(e.opens_for(t).date())
    assert day("2026-12-22T08:44:59") == "2026-12-22" and day("2026-12-22T08:45:00") == "2026-12-23"
    assert day("2026-12-22T00:00:00") == "2026-12-23"  # a bare date has no hour: the next day, as in the lab
    row = lambda t, got=0.0: {"t": t, "code": "ABCD", "k": "P", "files": [], "got": got}
    days = [pd.Timestamp(d) for d in ("2026-12-21", "2026-12-22", "2026-12-23")]
    look = lambda *rows: e.fresh_titles({"titles": dict(enumerate(rows))}, *days)
    evening = pd.Timestamp("2026-12-22 18:00", tz=WIB).timestamp()
    assert look(row("2026-12-22T20:00:00")) == [("P", "ABCD", False)]
    assert look(row("2026-12-21T20:00:00")) == []                       # it was for the 22nd, and was read in time
    assert look(row("2026-12-21T20:00:00", evening)) == [("P", "ABCD", True)]  # read after that open: one session late
    assert look(row("2026-12-18T20:00:00", evening)) == []              # older: left alone
    assert look(row("2026-10-01T20:00:00"), row("2026-12-22T20:00:00")) == []  # not the first in 90 days
    assert e.kind("rencana reverse stock split") is None and e.kind("rencana pemecahan saham perseroan") == "S"


def test_the_last_day_of_the_old_shares() -> None:
    form = "14 Juli 2025 Tanggal akhir perdagangan saham dengan nilai nominal lama di\nPasar Reguler\n15 Juli 2025 Tanggal awal"
    letter = "Akhir Perdagangan Saham dengan Nilai Nominal\r\nLama di Pasar Reguler /\r\nLast Trading Day\r\n: 17 Desember / December 2026"
    assert e.last_old(form) == "2025-07-14" and e.last_old(letter) == "2026-12-17" and e.last_old("Rencana") is None


def test_evening_orders_then_the_night_titles_before_the_open(real: Any, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    panel, _ = real
    # ten closes up in a row for every stock, so that an accounts plan passes the trend test
    flat = {k: v.ffill().bfill().copy() for k, v in panel.items()}
    for k in ("open", "high", "low", "close"):
        flat[k].iloc[:] = 1000.0
        flat[k].iloc[-10:] = 1200.0
    flat["volume"].iloc[:], flat["div"].iloc[:], flat["split"].iloc[:] = 1e8, 0.0, 0.0
    session = flat["close"].index[-1]
    a, b = (s[:4] for s in flat["close"].columns[:2])
    news = [("1", f"{session.date()}T16:00:00", a)]

    def get(path: str, **q: Any) -> bytes:
        if "GetAnnouncement" not in path:
            raise AssertionError(path)
        rows = [{"pengumuman": {"Id2": i, "TglPengumuman": t, "Kode_Emiten": c + "   ", "JudulPengumuman": "Rencana Penyampaian  Laporan Keuangan Kuartal III"}}
                for i, t, c in news if q["dateFrom"] <= t[:10].replace("-", "") <= q["dateTo"]]
        return json.dumps({"ResultCount": len(rows), "Replies": rows}).encode()

    clock = {"now": session.tz_localize(WIB).timestamp() + 18 * 3600}
    monkeypatch.setattr(e, "_get", get)
    monkeypatch.setattr(e.time, "sleep", lambda s: None)
    monkeypatch.setattr(e.time, "time", lambda: clock["now"])
    monkeypatch.setattr(e, "_wait", 0.0)
    monkeypatch.setattr(idx_panel, "load", lambda s, sessions=800: flat)
    monkeypatch.setattr(sb, "yahoo", lambda syms, start: {"^JKSE": pd.DataFrame({"close": 1.0}, flat["close"].index)})
    monkeypatch.setattr(bot, "_dir", lambda market="crypto": tmp_path)
    monkeypatch.setattr(bot, "settings", lambda market="crypto": {"running": True})
    monkeypatch.setattr(bot, "lid_closed", lambda: False)
    e._session.cache_clear()
    ledger = lambda: json.loads((tmp_path / e.FILE).read_text(encoding="utf-8"))
    e.tick(clock["now"])
    # the first run reads that day's titles as well: one published before the evening's look is a fresh event
    assert ledger()["error"] is None and [o["sym"] for o in ledger()["orders"]] == [f"{a}.JK"]
    news.append(("2", f"{session.date()}T21:30:00", b))
    clock["now"] = session.tz_localize(WIB).timestamp() + 86_400 + 8 * 3600
    e.tick(clock["now"])
    assert len(ledger()["orders"]) == 1                                  # 08:00: not yet
    clock["now"] += 46 * 60
    e.tick(clock["now"])
    assert [o["sym"] for o in ledger()["orders"]] == [f"{a}.JK", f"{b}.JK"]
    assert ledger()["orders"][1]["buy"] == 0.05 and ledger()["orders"][1]["max_value"] > 0
    before = ledger()
    e.tick(clock["now"] + 30)
    assert ledger() == before                                            # once a morning
    assert e.status()["tier"] == "MOONSHOT" and e.status()["halt_pct"] == 30
    e._session.cache_clear()
