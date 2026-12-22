"""Unlock Jump Short: the reviewer's weights, the live reading of DefiLlama's files, and a whole tick without the network."""

from __future__ import annotations

import json
from pathlib import Path

import httpx
import numpy as np
import pandas as pd
import pytest

from edgewise.forwardtest import bot
from edgewise.forwardtest import flow_book as fb
from edgewise.forwardtest import listing_short as ls
from edgewise.forwardtest import unlock_short as u

FIX = Path(__file__).parent / "fixtures" / "round19"
DAY = 86_400
NOW = pd.Timestamp("2026-12-22 00:05", tz="UTC").timestamp()
TODAY = int(NOW // DAY)


def test_same_weights_as_the_review() -> None:
    p, files = pd.read_parquet(FIX / "unlock_short.parquet"), json.loads((FIX / "unlock_short.json").read_text(encoding="utf-8"))
    held = pd.date_range("2026-02-01", "2026-06-30", tz="UTC")
    day = lambda d: int(d.timestamp() // DAY)
    # the last value of each reading, day by day, as the live book sees it
    jump = pd.DataFrame({s: [u.jumps(f, day(d), 30)[-1] for d in held] for s, f in files.items()}, held)
    first = pd.Series({s: pd.Timestamp(f["first"], tz="UTC") for s, f in files.items()})
    got = u.shorts(*(p[k][list(files)] for k in ("high", "low", "close", "qv")), jump, first, u.pick(NOW))
    want = p["want"].reindex(held)[list(files)]
    assert (want > 0).sum().sum() > 60
    pd.testing.assert_frame_equal(got.iloc[2:], want.iloc[2:], check_freq=False, check_exact=False, atol=1e-12)


def test_a_file_counts_from_the_day_it_was_first_served() -> None:
    f = {"start": TODAY - 100, "seen": TODAY - 1, "s": [100.0] * 110 + [150.0] * 100}
    got = u.jumps(f, TODAY, 30)
    assert np.isnan(got[0]) and got[1:] == [0.5, 0.5]


def test_labels_are_added_and_gaps_keep_the_last_value() -> None:
    raw = {"documentedData": {"data": [{"data": [{"timestamp": 0, "unlocked": 1}, {"timestamp": 3 * DAY, "unlocked": 4}]},
                                       {"data": [{"timestamp": DAY, "unlocked": 10}]}]}}
    assert u.supply(raw) == (0, [1.0, 11.0, 11.0, 14.0])


@pytest.fixture
def world(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> dict[str, list[str]]:
    """Two coins with a 50% unlock in 20 days, one of them too thin, and a paper folder of its own."""
    asked: dict[str, list[str]] = {"files": [], "etags": []}
    data = [{"timestamp": d * DAY, "unlocked": 100.0 if d < TODAY + 20 else 150.0} for d in range(TODAY - 200, TODAY + 200)]

    def http(path: str, etag: str | None = None) -> httpx.Response:
        req = httpx.Request("GET", f"{u.SOURCE}/{path}")
        if path == "emissionsProtocolsList":
            return httpx.Response(200, json=["ondo-finance", "sign"], headers={"last-modified": "Tue, 22 Dec 2026 00:00:00 GMT"}, request=req)
        asked["files"].append(path)
        asked["etags"].append(etag or "")
        if etag:
            return httpx.Response(304, request=req)
        return httpx.Response(200, json={"gecko_id": path, "documentedData": {"data": [{"data": data}]}}, headers={"etag": "v1"}, request=req)

    def klines(sym: str, days: int = 99) -> list[list[float]]:
        qv = 1e6 if sym == "SIGNUSDT" else 5e7
        return [[(TODAY - k) * DAY * 1000, 1, 1.1, 0.95, 1.0, 0, 0, qv] for k in range(days - 1, -1, -1)]

    others = [f"C{i}USDT" for i in range(120)]
    names = ["ONDOUSDT", "SIGNUSDT", *others]
    for name, value in {"CACHE": tmp_path / "cache", "_http": http, "_target": None, "_read": {},
                        "_gecko": lambda ids: [{"id": x, "symbol": x, "current_price": 1.0} for x in ids],
                        "_get": lambda url, **k: {"symbols": [{"symbol": s, "onboardDate": 0} for s in names]}}.items():
        monkeypatch.setattr(u, name, value)
    monkeypatch.setattr(ls, "basket", lambda now, live: others[:60])
    for name, value in {"coins": lambda: names, "_klines": klines, "prices": lambda: dict.fromkeys(names, 1.0),
                        "paid": lambda *a: {}}.items():
        monkeypatch.setattr(fb, name, value)
    monkeypatch.setattr(bot, "_dir", lambda market="crypto": tmp_path)
    monkeypatch.setattr(bot, "settings", lambda market="crypto": {"running": True})
    monkeypatch.setattr(bot, "lid_closed", lambda: False)
    return asked


def test_tick_shorts_the_liquid_coin_and_hedges_it(world: dict[str, list[str]], tmp_path: Path) -> None:
    u.tick(NOW)
    L = json.loads((tmp_path / u.FILE).read_text(encoding="utf-8"))
    assert L["error"] is None
    vol = np.log(1.1 / 0.95) / 1.665
    w = min(u.RISK / vol, u.CAP)
    assert L["positions"]["ONDOUSDT"]["weight"] == pytest.approx(-w, abs=1e-4)
    assert "SIGNUSDT" not in L["positions"]
    assert sum(p["weight"] for s, p in L["positions"].items() if s != "ONDOUSDT") == pytest.approx(w, abs=1e-3)
    assert u.status()["halt_pct"] == 20 and u.status()["tier"] == "MOONSHOT"
    assert (tmp_path / "cache/files/ondo-finance/2026-12-22.json.gz").exists()
    n = len(world["files"])
    u.tick(NOW + 60)
    assert len(world["files"]) == n                 # nothing is due: no request
    u.tick(NOW + DAY - 200)
    u._read.clear()
    u.tick(NOW + DAY)
    assert world["etags"][n:] == ["v1", "v1"]       # the next day an unchanged file is asked for by its etag
    assert json.loads((tmp_path / u.FILE).read_text(encoding="utf-8"))["last"] == NOW + DAY


def test_a_dead_feed_trades_nothing(world: dict[str, list[str]], tmp_path: Path) -> None:
    u.tick(NOW + 10 * DAY)
    L = json.loads((tmp_path / u.FILE).read_text(encoding="utf-8"))
    assert "days old" in L["error"] and not L["positions"]
