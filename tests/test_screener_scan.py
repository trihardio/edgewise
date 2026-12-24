"""screener/scan.py: a symbol is listed when most of a strategy's conditions hold, with the strategy's own plan."""
import json
import subprocess
import sys
import time
from typing import ClassVar

import numpy as np
import pandas as pd
import pytest

from lemma.screener import scan
from lemma.strategies.spec import load_spec

YAML = """
name: Test Rise
market: crypto
symbols: [BINANCE:BTCUSDT]
timeframe: 1h
indicators:
  ma: sma(close, 5)
long:
  rules:
    - close > ma
    - close > 0
  confluences:
    min_score: 2
    items:
      - {name: Above 1, when: "close > 1", weight: 1}
      - {name: Huge volume, when: "volume > 1e12", weight: 1}
      - {name: Positive, when: "close > -1", weight: 1}
short:
  rules:
    - close < ma
  confluences:
    min_score: 1
    items:
      - {name: Below 1, when: "close < 1", weight: 1}
exit:
  stop: {type: atr, length: 14, mult: 1.0}
  target: {type: rr, value: 2}
"""


def _bars(n: int = 120) -> pd.DataFrame:
    c = pd.Series(100 + np.arange(n) * 0.5)
    df = pd.DataFrame({"open": c - 0.2, "high": c + 1, "low": c - 1, "close": c, "volume": 1000.0})
    df.index = pd.date_range("2026-01-01", periods=n, freq="h", tz="UTC")
    return df


def test_a_buy_stop_strategy_plans_from_one_tick_above_the_last_high(tmp_path):
    """entry.stop (D-164): the plan is the order the backtest places, never a market entry at the close."""
    idx = YAML.replace("market: crypto", "market: idx").replace("BINANCE:BTCUSDT", "IDX:BBRI").replace("timeframe: 1h", "timeframe: 1d")
    plain, stop = tmp_path / "plain.yaml", tmp_path / "stop.yaml"
    plain.write_text(idx)
    stop.write_text(idx.replace("exit:", "entry:\n  stop: {within_bars: 2}\nexit:"))
    df = _bars()
    was = scan.evaluate(load_spec(plain), df, ("long",))[0]["plan"]
    pl = scan.evaluate(load_spec(stop), df, ("long",))[0]["plan"]
    high = float(df["high"].iloc[-1])
    assert was["entry"] == float(df["close"].iloc[-1]) and not was.get("entry_stop")
    assert pl["entry"] == high + 1  # IDX prices under 200 move in steps of 1
    assert pl["entry"] - pl["stop"] == pytest.approx(was["entry"] - was["stop"])  # the signal's own distances
    assert pl["targets"][0] - pl["entry"] == pytest.approx(was["targets"][0] - was["entry"])
    assert pl["entry_stop"] == {"within_bars": 2, "bar_time": int(df.index[-1].timestamp())}


def test_most_conditions_list_a_symbol_and_name_what_is_missing(tmp_path):
    p = tmp_path / "s.yaml"
    p.write_text(YAML)
    out = scan.evaluate(load_spec(p), _bars(), ("long", "short"))
    assert [c["side"] for c in out] == ["long"]  # the short meets 0 of 2: not listed
    (c,) = out
    assert (c["met"], c["total"], c["missing"], c["fired"]) == (4, 5, ["Huge volume"], True)  # score 2 >= min 2
    pl = c["plan"]
    assert pl["stop"] < pl["entry"] < pl["targets"][0]
    assert abs((pl["targets"][0] - pl["entry"]) / (pl["entry"] - pl["stop"]) - 2) < 1e-9


def test_rank_puts_the_best_trade_first_and_caps_rows_per_symbol(monkeypatch):
    monkeypatch.setattr(scan, "PER_SYMBOL", 1)
    rows = [{"symbol": "A", "grade": "C", "fired": False, "score": 60, "share": 0.8},
            {"symbol": "A", "grade": "B", "fired": True, "score": 70, "share": 1.0},
            {"symbol": "B", "grade": "B", "fired": False, "score": 75, "share": 0.9}]
    assert [(r["symbol"], r["grade"], r["fired"]) for r in scan.rank(rows)] == [("A", "B", True), ("B", "B", False)]


def test_rank_keeps_every_fired_row_past_the_cap_only_when_asked(monkeypatch):
    """The IDX forward bot takes every setup that fired (2026-12-13), so the IDX scan never cuts one off."""
    monkeypatch.setattr(scan, "MAX_ROWS", 2)
    rows = [{"symbol": s, "grade": g, "fired": f, "score": 50, "share": 0.8}
            for s, g, f in (("A", "A", False), ("B", "B", False), ("C", "D", True), ("D", "C", False), ("E", "F", True))]
    assert [r["symbol"] for r in scan.rank(rows)] == ["A", "B"]
    assert [r["symbol"] for r in scan.rank(rows, all_fired=True)] == ["A", "B", "C", "E"]


def test_the_idx_scan_covers_every_stock_that_traded_in_the_last_20_sessions(monkeypatch):
    from lemma.brief import build, picks
    dates = pd.date_range("2026-11-02", periods=25, freq="B")
    names = {"AAAA": "a", "BBBB": "b", "CCCC": "c", "DDDD": "d"}
    vol = pd.DataFrame(0.0, index=dates, columns=list(names))
    vol["AAAA"] = 1e6                                # every session
    vol.iloc[-3, vol.columns.get_loc("BBBB")] = 100  # once, three sessions ago: in, though its median is 0
    vol.iloc[-21, vol.columns.get_loc("CCCC")] = 1e6  # 21 sessions ago: out
    value = pd.DataFrame({"AAAA": 5e9, "BBBB": 0.0, "CCCC": 0.0, "DDDD": np.nan}, index=dates)

    class Ctx:
        def __init__(self):
            self.dates, self.names, self.p, self.f = dates, names, {"raw_volume": vol}, {"value20": value}

        def last_date(self):
            return dates[-1]

        def row(self, d):
            return len(dates) - 1

    monkeypatch.setattr(build.Context, "load", classmethod(lambda cls: Ctx()))
    monkeypatch.setattr(picks, "_frame", lambda ctx, i, t, tf: pd.DataFrame())
    hourly: list[int] = []
    monkeypatch.setattr(scan, "_stock_hourly", lambda uni, *a: hourly.append(len(uni)))
    for kind in ("swing", "intraday"):
        uni, _, what = scan._universe("idx", kind, "all", ["1d"], 0.0, [])
        assert [(u["symbol"], u["value"]) for u in uni] == [("IDX:AAAA", 5e9), ("IDX:BBBB", 0.0)]
        assert "every IDX stock that traded in the last 20 sessions (2)" in what
    assert hourly == [2]  # intraday: every one of them on hourly bars, no most-traded cap


@pytest.mark.parametrize(("tf", "quiet"), [("1d", "volume"), ("1h", "late")])
def test_an_idx_stock_with_no_trade_on_its_last_bar_is_skipped(monkeypatch, tf, quiet):
    """Daily: the panel fills a missed session with a flat zero-volume bar. Hourly: a series that ends early is halted
    or late. The relative-strength benchmark keeps to the liquid stocks."""
    idx = pd.date_range("2026-01-01", periods=80, freq="1D" if tf == "1d" else "1h", tz="UTC")
    df = pd.DataFrame({"open": 100.0, "high": 101.0, "low": 99.0, "close": 100.0, "volume": 1e6}, index=idx)
    odd = df.copy()
    if quiet == "volume":
        odd.iloc[-1, odd.columns.get_loc("volume")] = 0.0
    else:
        odd = odd.iloc[:-1]
    uni = [{"symbol": "IDX:LIQ", "name": "", "value": 5e9}, {"symbol": "IDX:THIN", "name": "", "value": 1e8},
           {"symbol": "IDX:ODD", "name": "", "value": 5e9}]
    bars = {("IDX:LIQ", tf): df, ("IDX:THIN", tf): df.copy(), ("IDX:ODD", tf): odd}
    benched: list[set] = []
    monkeypatch.setattr(scan, "strategies", lambda m, k, retired=False: [
        {"spec": "strategies/t.yaml", "name": "T", "tf": tf, "grade": "B", "parsed": None, "job": None}])
    monkeypatch.setattr(scan, "_universe", lambda *a: (uni, bars, "x"))
    monkeypatch.setattr(scan, "_bench", lambda b, t: benched.append({s for s, _ in b}) or None)
    monkeypatch.setattr(scan, "_pump_flags", lambda *a: {})
    monkeypatch.setattr(scan, "hold_text", lambda *a: "")
    monkeypatch.setattr(scan, "eta", lambda *a: None)
    monkeypatch.setattr(scan.tradegrade, "grade_trade", lambda *a: {"grade": "B", "score": 80.0, "risk": "low", "rr": 2.0, "why": []})
    monkeypatch.setattr(scan, "evaluate", lambda spec, d, sides, min_share=0.7: [
        {"side": "long", "fired": True, "share": 1.0, "met": 5, "total": 5, "missing": [],
         "plan": {"entry": 100.0, "stop": 95.0, "targets": [110.0], "atr_pct": 1.0}}])
    monkeypatch.setattr(scan.idx_order, "_latest", lambda session: (None, "no ranking in this test"))
    out = scan.scan("idx", "swing" if tf == "1d" else "intraday")
    assert ("stock_order" in out) == (tf == "1d")  # the hourly list keeps its order
    assert sorted(r["symbol"] for r in out["rows"]) == ["IDX:LIQ", "IDX:THIN"]
    assert out["what"] == "x; 1 skipped: no trade on their last bar"
    assert benched == [{"IDX:LIQ", "IDX:ODD"}]  # stocks trading at least Rp 1 bn a day


def test_hold_text_reads_the_time_stop():
    class S:
        exit: ClassVar[dict] = {"time_stop_bars": 48}
    assert scan.hold_text(S, "crypto", "1h") == "up to 2.0 days"
    assert scan.hold_text(S, "idx", "1d") == "up to 48 sessions"
    S.exit = {}
    assert scan.hold_text(S, "crypto", "1h") is None


def test_a_job_runs_and_a_second_start_while_running_is_reused(tmp_path, monkeypatch):
    monkeypatch.setattr(scan, "JOBS", tmp_path)
    monkeypatch.setattr(scan, "scan", lambda m, k, v, progress=None: {"rows": [], "universe": 3, "market": m})
    job = scan.start("crypto", "intraday", "bybit", detach=False)
    done = scan.get(job)
    assert done["status"] == "done" and done["result"]["universe"] == 3 and done["venue"] == "bybit"
    assert scan.latest("crypto", "intraday", "bybit")["job_id"] == job and scan.latest("crypto", "swing", "bybit") is None
    running = {**done, "status": "running"}
    scan._write(running)
    assert scan.start("crypto", "intraday", "bybit", detach=False) == job  # not a second scan
    with pytest.raises(scan.ScanError):
        scan.start("fx", "swing")
    assert scan.get("../../etc") is None  # a bad id never reaches the file system


def test_a_scan_the_mac_slept_through_is_running_not_stopped(tmp_path, monkeypatch):
    # 2026-12-06: lid closed, the bot started scans in seconds-long dark wakes; each froze, was reported "stopped" after
    # 15 wall minutes, a new one started on top, and on wake they all ran at once and filled Binance's request limit
    monkeypatch.setattr(scan, "JOBS", tmp_path)
    t = time.time() - 8 * 3600
    scan._write({"job_id": "a" * 12, "status": "running", "started": t, "updated": t})  # beat = awake time now
    assert scan.get("a" * 12)["status"] == "running"
    path = tmp_path / f"{'a' * 12}.json"
    path.write_text(json.dumps(json.loads(path.read_text()) | {"beat": time.monotonic() - scan.STALE_RUN - 1}))
    assert scan.get("a" * 12)["error"] == "The scan stopped without finishing. Run it again."  # awake and silent
    path.write_text(json.dumps({"job_id": "a" * 12, "status": "running", "started": t, "updated": t}))
    assert scan.get("a" * 12)["status"] == "error"  # a file from before the awake clock: wall time, as before


def test_a_scan_whose_process_died_is_stopped_at_once(tmp_path, monkeypatch):
    monkeypatch.setattr(scan, "JOBS", tmp_path)
    proc = subprocess.Popen([sys.executable, "-c", "input()"], stdin=subprocess.PIPE)
    monkeypatch.setitem(scan._PROCS, "a" * 12, proc)
    scan._write({"job_id": "a" * 12, "status": "running", "started": time.time(), "updated": time.time()})
    assert scan.get("a" * 12)["status"] == "running"
    proc.kill()
    proc.communicate()
    assert scan.get("a" * 12)["error"] == "The scan stopped without finishing. Run it again."
    scan._write({"job_id": "a" * 12, "status": "done", "started": time.time()})
    assert scan.get("a" * 12)["status"] == "done"  # a finished scan's process is gone too


def test_a_scan_the_mac_slept_through_runs_again(tmp_path, monkeypatch):
    monkeypatch.setattr(scan, "JOBS", tmp_path)
    real, slept, naps, calls = time.time, {"s": 0.0}, [], []
    monkeypatch.setattr(time, "time", lambda: real() + slept["s"])  # wall time runs on while the awake clock stands

    def fake(m, k, v, progress=None):
        calls.append(k)
        if naps:
            slept["s"] += naps.pop()
        return {"rows": [], "universe": 3, "market": m}
    monkeypatch.setattr(scan, "scan", fake)
    naps[:] = [3600]  # slept once: the second, fresh scan is the result
    assert scan.get(scan.start("crypto", "swing", "all", detach=False))["status"] == "done" and calls == ["swing"] * 2
    naps[:], calls[:] = [3600, 3600], []  # slept through both: out-of-date bars are never a result
    job = scan.get(scan.start("crypto", "intraday", "all", detach=False))
    assert job["status"] == "error" and "slept" in job["error"] and calls == ["intraday"] * 2


def test_routes_start_read_and_reject(tmp_path, monkeypatch):
    from fastapi.testclient import TestClient

    from lemma.api.app import app
    monkeypatch.setattr(scan, "JOBS", tmp_path)
    real = scan.start
    monkeypatch.setattr(scan, "start", lambda m, k, v="binance": real(m, k, v, detach=False))
    monkeypatch.setattr(scan, "scan", lambda m, k, v, progress=None: {"rows": [], "universe": 0, "market": m})
    c = TestClient(app)
    job = c.post("/api/screener/scan", json={"market": "idx", "kind": "swing"}).json()["job_id"]
    assert c.get(f"/api/screener/scan/{job}").json()["status"] == "done"
    assert c.get("/api/screener/scan", params={"market": "idx", "kind": "swing"}).json()["job_id"] == job
    assert c.get("/api/screener/scan", params={"market": "us", "kind": "swing"}).json() is None
    assert c.post("/api/screener/scan", json={"market": "fx", "kind": "swing"}).status_code == 422
    assert c.get("/api/screener/scan/zzz").status_code == 404


def test_eta_reads_how_fast_the_strategys_trades_reached_the_target():
    trades = [{"to_r": {"1": 2, "2": 6}} for _ in range(10)] + [{"to_r": {"1": 4}} for _ in range(10)]
    idx = scan.eta(trades, 2.0, "1d", "idx")
    assert idx["unit"] == "sessions" and idx["hit_pct"] == 50.0 and idx["median_days"] == 6
    crypto = scan.eta(trades, 2.0, "4h", "crypto")  # six 4h bars are one day of 24/7 trading
    assert crypto["unit"] == "days" and crypto["median_days"] == 1.0
    assert scan.eta([], 2.0, "1d", "idx") is None and scan.eta(trades, None, "1d", "idx") is None


def test_pump_flags_match_the_movers_pair_to_the_tables_perpetual(monkeypatch):
    from lemma.backtest import pumps
    monkeypatch.setattr(pumps, "crypto_movers", lambda venue, top=30: {"rows": [
        {"symbol": "BINANCE:THEUSDT", "stage": "extended"}, {"symbol": "BINANCE:BTCUSDT", "stage": "quiet"}]})
    uni = [{"symbol": "BINANCE:THEUSDT.P"}, {"symbol": "BINANCE:BTCUSDT.P"}]
    assert scan._pump_flags("crypto", "binance", uni, {}) == {"BINANCE:THEUSDT.P": "pump stage: extended"}


def test_empty_kind_says_why_and_points_to_the_other_kind(monkeypatch, tmp_path):
    from lemma.screener import scan
    from lemma.strategies import editor
    monkeypatch.setattr(editor, "TRASH", tmp_path)  # the archive differs from one machine to the next
    note = scan.empty_note("crypto", "intraday")
    assert note.startswith("No CRYPTO intraday strategy") and "Swing has" in note
    assert scan.empty_note("us", "intraday").startswith("No US intraday strategy has been built yet")


def test_an_empty_kind_whose_strategies_were_archived_does_not_say_none_was_built(monkeypatch, tmp_path):
    from lemma.screener import scan
    from lemma.strategies import editor
    monkeypatch.setattr(editor, "TRASH", tmp_path)
    entries = []
    for name, market, tf in (("a", "us", "1h"), ("b", "us", "15m"), ("daily", "us", "1d"), ("other", "crypto", "1h")):
        (tmp_path / f"{name}.yaml").write_text(f"name: {name}\nmarket: {market}\ntimeframe: {tf}\n")
        entries.append({"spec": f"strategies/{name}.yaml", "file": f"{name}.yaml", "targets": []})
    entries.append(dict(entries[0]))  # archived, restored and archived again: still one strategy
    entries.append({"spec": "strategies/gone.yaml", "file": "gone.yaml", "targets": []})  # its file was removed
    (tmp_path / "deleted.json").write_text(json.dumps(entries))
    note = scan.empty_note("us", "intraday")
    assert note.startswith("No US intraday strategy is live: 2 are in the Tester's archive") and "built yet" not in note


def _fake_crypto(monkeypatch, fail):
    """Four coins listed on Bybit, whose candle request for BBBUSDT raises `fail`."""
    from lemma.screener import crypto
    rows = [{"symbol": f"BYBIT:{t}USDT.P", "ticker": f"{t}USDT", "vol_1d": v, "venues": ["bybit"]}
            for t, v in (("AAA", 9e9), ("BBB", 5e6), ("CCC", 10.0), ("DDD", 1.0))]
    monkeypatch.setattr(crypto, "listing", lambda venue: (rows, {"bybit": len(rows)}, {}))
    monkeypatch.setattr(scan.time, "sleep", lambda s: None)

    def bars(venue, ticker, tf, now):
        if ticker == "BBBUSDT" and fail:
            raise fail
        return pd.DataFrame({"close": [1.0]})
    monkeypatch.setattr(scan, "crypto_bars", bars)


def test_crypto_intraday_loads_every_listed_coin_on_every_timeframe(monkeypatch):
    _fake_crypto(monkeypatch, None)
    errors = []
    uni, bars, _ = scan._universe("crypto", "intraday", "bybit", ["15m", "1h"], 0.0, errors)
    assert len(uni) == 4 and len(bars) == 8 and errors == []  # no volume floor, no top-N


@pytest.mark.parametrize(("code", "says"), [(403, "partial"), (429, "partial"), (500, "BBBUSDT")])
def test_a_coin_lost_to_an_http_error_is_never_silent(monkeypatch, code, says):
    import urllib.error
    _fake_crypto(monkeypatch, urllib.error.HTTPError("u", code, "x", None, None))
    errors = []
    scan._universe("crypto", "intraday", "bybit", ["1h"], 0.0, errors)
    assert errors and says in errors[0]


def test_bybit_requests_are_paced_under_the_ip_limit(monkeypatch):
    from lemma.screener import crypto
    clock = {"t": 100.0}
    monkeypatch.setattr(crypto, "_bybit_next", 0.0)
    monkeypatch.setattr(crypto.time, "monotonic", lambda: clock["t"])
    monkeypatch.setattr(crypto.time, "sleep", lambda s: clock.__setitem__("t", clock["t"] + s))
    for _ in range(1030):  # one table build: candles and open interest for ~515 coins
        crypto.bybit_wait()
    assert 1030 / (clock["t"] - 100.0) < 30  # Bybit's candles refill at ~30 a second (measured 2026-11-29)


def test_a_coin_that_fails_once_is_tried_again(monkeypatch):
    _fake_crypto(monkeypatch, None)
    load, calls = scan.crypto_bars, []

    def flaky(venue, ticker, tf, now):
        calls.append(ticker)
        if ticker == "BBBUSDT" and calls.count(ticker) == 1:
            raise RuntimeError("Bybit refused the candles")
        return load(venue, ticker, tf, now)
    monkeypatch.setattr(scan, "crypto_bars", flaky)
    errors = []
    _, bars, what = scan._universe("crypto", "intraday", "bybit", ["1h"], 0.0, errors)
    assert len(bars) == 4 and errors == [] and "except" not in what
    assert len(calls) == 5  # only the failed coin is asked twice


def _coin(venue, ticker, last, vol=1e6):
    return {"ticker": ticker, "symbol": f"{venue.upper()}:{ticker}.P", "last": last, "vol_1d": vol}


def test_one_row_per_coin_with_the_venues_that_list_it():
    from lemma.screener import crypto
    rows = crypto.merge(
        [_coin("binance", "BTCUSDT", 60_000), _coin("binance", "1000SHIBUSDT", 0.01), _coin("binance", "TURBOUSDT", 0.004),
         _coin("binance", "PUMPUSDT", 0.005), _coin("binance", "XYZUSDT", 1.0), _coin("binance", "DEADUSDT", 2.0, 0)],
        [_coin("bybit", "BTCUSDT", 60_010), _coin("bybit", "SHIB1000USDT", 0.01), _coin("bybit", "1000TURBOUSDT", 4.0),
         _coin("bybit", "PUMPFUNUSDT", 0.005), _coin("bybit", "XYZUSDT", 50.0), _coin("bybit", "DEADUSDT", 2.0)])
    got = {r["symbol"]: r["venues"] for r in rows}
    both = ["binance", "bybit"]
    assert got == {"BINANCE:BTCUSDT.P": both, "BINANCE:1000SHIBUSDT.P": both, "BINANCE:TURBOUSDT.P": both,
                   "BINANCE:PUMPUSDT.P": both, "BYBIT:DEADUSDT.P": both,  # no Binance trades: Bybit's row
                   "BINANCE:XYZUSDT.P": ["binance"], "BYBIT:XYZUSDT.P": ["bybit"]}  # same name, other price: two coins


def test_the_combined_table_shows_one_venue_and_says_so_when_the_other_fails(monkeypatch):
    from lemma.screener import ScreenerError, crypto

    class T:
        def __init__(self, out):
            self.out = out

        def get(self):
            if isinstance(self.out, Exception):
                raise self.out
            return self.out
    ok = {"rows": [_coin("binance", "BTCUSDT", 1.0)], "source": "s", "as_of": "t", "stale": False, "error": None}
    monkeypatch.setattr(crypto, "_tables", {"binance": T(ok), "bybit": T(ScreenerError("down"))})
    t = crypto.table("all")
    assert len(t["rows"]) == 1 and t["missing_venues"] == ["bybit"] and "Bybit: down" in t["error"]
    monkeypatch.setattr(crypto, "_tables", {v: T(ScreenerError("down")) for v in crypto.VENUES})
    with pytest.raises(ScreenerError):
        crypto.table("all")


def test_a_limit_on_one_venue_does_not_stop_the_other(monkeypatch):
    import urllib.error

    from lemma.screener import crypto
    rows = crypto.merge([_coin("binance", f"A{i}USDT", 1.0) for i in "BCD"], [_coin("bybit", f"Z{i}USDT", 1.0) for i in "BCD"])
    monkeypatch.setattr(crypto, "listing", lambda venue: (rows, {"binance": 3, "bybit": 3}, {}))
    monkeypatch.setattr(scan.time, "sleep", lambda s: None)

    def bars(venue, ticker, tf, now):
        if venue == "binance":
            raise urllib.error.HTTPError("u", 429, "x", None, None)
        return pd.DataFrame({"close": [1.0]})
    monkeypatch.setattr(scan, "crypto_bars", bars)
    errors = []
    _, got, what = scan._universe("crypto", "intraday", "all", ["1h"], 0.0, errors)
    assert {s for s, _ in got} == {"BYBIT:ZBUSDT.P", "BYBIT:ZCUSDT.P", "BYBIT:ZDUSDT.P"}
    assert errors[0].startswith("Binance limited") and "partial" in errors[0] and "3 on Binance, 3 on Bybit" in what


def _retired_only(monkeypatch, tmp_path, graded):
    """No live strategy, and these retired ones: {file name: (grade, score)}."""
    from lemma.backtest import grade as gr
    from lemma.screener import hunt
    (tmp_path / "strategies").mkdir()
    found = []
    for name, (grade, score) in graded.items():
        spec = f"strategies/{name}.yaml"
        (tmp_path / spec).write_text(
            f"name: {name}\nmarket: crypto\nsymbols: [BINANCE:BTCUSDT]\ntimeframe: 1h\nkind: intraday\nstatus: rejected\n"
            "long: {rules: ['close > open']}\nexit: {stop: {type: percent, value: 2}, target: {type: rr, value: 2}}\n")
        found.append({"spec": spec, "name": name, "tf": "1h", "grade_info": {"grade": grade, "score": score}})
    monkeypatch.setattr(scan, "ROOT", tmp_path)
    monkeypatch.setattr(gr, "strategy_grades", lambda *a: [])
    monkeypatch.setattr(hunt, "strategies_for", lambda market, grades, retired=False: found if retired else [])


def test_crypto_intraday_with_no_live_strategy_screens_every_coin_watch_only(monkeypatch, tmp_path):
    _retired_only(monkeypatch, tmp_path, {"old": ("D", 40.0), "old-v2": ("C", 60.0), "other": ("D", 30.0), "bad": ("F", 90.0)})
    live = scan.strategies("crypto", "intraday")
    retired = scan.strategies("crypto", "intraday", retired=True)
    stems = [s["spec"].split("/")[-1].removesuffix(".yaml").split("-v")[0] for s in retired]
    assert live == [] and retired and len(stems) == len(set(stems)) and all(s["grade"] in tuple("ABCD") for s in retired)
    assert [s["name"] for s in retired] == ["old-v2", "other"]  # the best version of each, and none graded F
    rng = np.random.default_rng(1)
    close = 100 + np.cumsum(rng.normal(0, 1, 300))
    idx = pd.date_range("2026-01-01", periods=300, freq="1h", tz="UTC")
    df = pd.DataFrame({"open": close, "high": close + 1, "low": close - 1, "close": close, "volume": 1e6}, index=idx)
    uni = [{"symbol": "BYBIT:AAAUSDT.P", "name": "AAAUSDT", "value": 1e9, "venues": ["bybit"]}]
    monkeypatch.setattr(scan, "_universe", lambda m, k, v, tfs, *a: (uni, {(uni[0]["symbol"], tf): df.copy() for tf in tfs}, "x"))
    monkeypatch.setattr(scan, "_pump_flags", lambda *a: {})
    plan = {"entry": 100.0, "stop": 99.0, "targets": [103.0], "atr_pct": 1.0}
    monkeypatch.setattr(scan, "evaluate", lambda spec, d, sides, min_share=0.7: [
        {"side": "long", "fired": True, "share": 1.0, "met": 5, "total": 5, "missing": [], "plan": plan}])
    out = scan.scan("crypto", "intraday")
    assert out["scanned"] == 1 and out["watch_only"] and out["note"].startswith("Watch only, no tested edge")
    assert out["rows"] and all(r["watch_only"] and r["grade"] in "DF" and r["venues"] == ["bybit"] for r in out["rows"])


def test_crypto_intraday_with_no_strategy_at_all_still_screens_every_coin_for_limit_plans(monkeypatch, tmp_path):
    _retired_only(monkeypatch, tmp_path, {})
    uni = [{"symbol": "BINANCE:AAAUSDT.P", "name": "AAAUSDT", "value": 1e9, "venues": ["binance"]}]
    asked = []
    monkeypatch.setattr(scan, "_universe", lambda m, k, v, tfs, *a: (uni, {(uni[0]["symbol"], tf): None for tf in tfs}, "x"))
    monkeypatch.setattr(scan, "_pump_flags", lambda *a: {})
    monkeypatch.setattr(scan, "_bench", lambda *a: None)
    monkeypatch.setattr(scan, "volume_ranks", lambda uni, bars: None)
    monkeypatch.setattr(scan, "coin_plans", lambda u, *a: asked.append(u) or ([{"symbol": u[0]["symbol"]}], "1 coin"))
    out = scan.scan("crypto", "intraday")
    assert out["rows"] == [] and not out["watch_only"] and out["strategies"] == [] and out["note"]
    assert asked == [uni] and out["coins"] and out["scanned"] == out["universe"] == 1


GROUPS = [{"to": 1, "result": "supported", "trades": 40, "avg_r": 0.2, "period": "2025-26"},
          {"to": 2, "result": "failed", "trades": 90, "avg_r": -0.3, "period": "2025-26"}, {"to": None, "result": "unknown"}]


def test_coins_are_ranked_by_30_days_of_money_traded_on_binance_only():
    def bars(volumes):
        return pd.DataFrame({"close": 1.0, "volume": volumes})
    uni = [{"symbol": s} for s in ("BINANCE:AUSDT.P", "BINANCE:BUSDT.P", "BINANCE:CUSDT.P", "BINANCE:NEWUSDT.P",
                                   "BINANCE:DUSDT.P", "BYBIT:XUSDT.P")]
    got = scan.volume_ranks(uni, {
        ("BINANCE:AUSDT.P", "1d"): bars([900.0] * 20 + [1.0] * 30),  # large, but not in the last 30 days
        ("BINANCE:BUSDT.P", "1d"): bars([5.0] * 30), ("BINANCE:CUSDT.P", "1d"): bars([3.0] * 30),
        ("BINANCE:NEWUSDT.P", "1d"): bars([99.0] * 29), ("BYBIT:XUSDT.P", "1d"): bars([50.0] * 30),
        ("BINANCE:DUSDT.P", "4h"): bars([70.0] * 30)})
    assert got == ({"BINANCE:BUSDT.P": 1, "BINANCE:CUSDT.P": 2, "BINANCE:AUSDT.P": 3}, 1)  # D has no daily bars
    assert scan.volume_ranks([{"symbol": "BYBIT:XUSDT.P"}], {("BYBIT:XUSDT.P", "1d"): bars([1.0] * 30)}) is None  # no Binance
    assert scan.volume_ranks(uni, {("BINANCE:DUSDT.P", "4h"): bars([1.0] * 30)}) is None  # no daily bars at all


@pytest.mark.parametrize(("rank", "first", "result"), [(1, 1, "supported"), (2, 2, "failed"), (3, 3, "unknown"), (700, 3, "unknown")])
def test_a_coins_size_group(rank, first, result):
    got = scan.size_test(GROUPS, "BINANCE:AUSDT.P", ({"BINANCE:AUSDT.P": rank}, 0))
    assert (got["rank"], got["first"], got["result"]) == (rank, first, result)


@pytest.mark.parametrize(("rank", "missing", "result"), [
    (26, 10, "supported"), (26, 14, "supported"), (26, 15, "unavailable"),  # the 100 missing coins of the review: 26 was 56
    (26, 100, "unavailable"), (41, 59, "failed"), (41, 60, "unavailable"), (300, 200, "unknown")])
def test_missing_coins_cannot_move_a_coin_into_a_better_group(rank, missing, result):
    groups = [{"to": 40, "result": "supported"}, {"to": 100, "result": "failed"}, {"to": None, "result": "unknown"}]
    assert scan.size_test(groups, "A", ({"A": rank}, missing))["result"] == result


def test_a_coin_without_a_rank_is_unknown_and_a_strategy_without_groups_says_nothing():
    assert scan.size_test(GROUPS, "BYBIT:XUSDT.P", ({"BINANCE:AUSDT.P": 1}, 0)) == {"rank": None, "result": "unknown"}
    assert scan.size_test(GROUPS, "BYBIT:XUSDT.P", None) == {"rank": None, "result": "unavailable"}
    assert scan.size_test(None, "BINANCE:AUSDT.P", ({"BINANCE:AUSDT.P": 5}, 0)) is None


def test_a_setup_is_capped_at_d_only_on_coins_of_a_size_its_strategy_failed_on(monkeypatch):
    idx = pd.date_range("2026-01-01", periods=80, freq="1D", tz="UTC")
    close = 100 + np.arange(80.0)

    def bars(volume):
        return pd.DataFrame({"open": close, "high": close + 1, "low": close - 1, "close": close, "volume": volume}, index=idx)
    names = {"BINANCE:BIGUSDT.P": 9.0, "BINANCE:MIDUSDT.P": 5.0, "BINANCE:TINYUSDT.P": 1.0, "BYBIT:ONLYUSDT.P": 20.0}
    uni = [{"symbol": s, "name": s, "value": 1e9, "venues": []} for s in names]
    monkeypatch.setattr(scan, "strategies", lambda m, k, retired=False: [] if retired else [
        {"spec": "strategies/t.yaml", "name": "T", "tf": "1d", "grade": "A", "parsed": None, "job": None, "coin_ranks": GROUPS}])
    monkeypatch.setattr(scan, "_universe", lambda *a: (uni, {(s, "1d"): bars(v) for s, v in names.items()}, "x"))
    monkeypatch.setattr(scan, "_pump_flags", lambda *a: {})
    monkeypatch.setattr(scan, "hold_text", lambda *a: "")
    monkeypatch.setattr(scan, "eta", lambda *a: None)
    monkeypatch.setattr(scan, "coin_plans", lambda *a: ([], ""))
    monkeypatch.setattr(scan.tradegrade, "grade_trade", lambda *a: {"grade": "A", "score": 90.0, "risk": "low", "rr": 3.0, "why": []})
    monkeypatch.setattr(scan, "evaluate", lambda spec, d, sides, min_share=0.7: [
        {"side": "long", "fired": True, "share": 1.0, "met": 5, "total": 5, "missing": [],
         "plan": {"entry": 100.0, "stop": 95.0, "targets": [115.0], "atr_pct": 1.0}}])
    rows = {r["symbol"]: r for r in scan.scan("crypto", "swing")["rows"]}
    assert {s: (r["size_test"]["result"], r["grade"]) for s, r in rows.items()} == {
        "BINANCE:BIGUSDT.P": ("supported", "A"), "BINANCE:MIDUSDT.P": ("failed", "D"),
        "BINANCE:TINYUSDT.P": ("unknown", "A"), "BYBIT:ONLYUSDT.P": ("unknown", "A")}
    assert any("volume rank 2" in w and "-0.30R" in w for w in rows["BINANCE:MIDUSDT.P"]["why"])


def test_a_strategy_tested_on_one_list_is_scanned_on_that_list_only(monkeypatch):
    """The US scan covers about 520 stocks, and a Nasdaq-100 strategy was tested on 101 of them."""
    idx = pd.date_range("2026-01-01", periods=80, freq="1D", tz="UTC")
    df = pd.DataFrame({"open": 100.0, "high": 101.0, "low": 99.0, "close": 100.0, "volume": 1e6}, index=idx)
    uni = [{"symbol": s, "name": s, "value": 1e9} for s in ("US:AAPL", "US:ASML", "US:JPM")]
    base = {"tf": "1d", "grade": "B", "parsed": None, "job": None}
    monkeypatch.setattr(scan, "strategies", lambda m, k, retired=False: [
        base | {"spec": "strategies/n.yaml", "name": "Nasdaq only", "universe": "ndx100"},
        base | {"spec": "strategies/a.yaml", "name": "Any stock", "universe": None}])
    monkeypatch.setattr(scan, "_universe", lambda *a: (uni, {(u["symbol"], "1d"): df.copy() for u in uni}, "x"))
    monkeypatch.setattr(scan, "_pump_flags", lambda *a: {})
    monkeypatch.setattr(scan, "hold_text", lambda *a: "")
    monkeypatch.setattr(scan, "eta", lambda *a: None)
    monkeypatch.setattr(scan, "evaluate", lambda spec, d, sides, min_share=0.7: [
        {"side": "long", "fired": True, "share": 1.0, "met": 5, "total": 5, "missing": [],
         "plan": {"entry": 100.0, "stop": 95.0, "targets": [115.0], "atr_pct": 1.0}}])
    got = {(r["strategy"], r["symbol"]) for r in scan.scan("us", "swing")["rows"]}
    assert got == {("Nasdaq only", "US:AAPL"), ("Nasdaq only", "US:ASML"),
                   ("Any stock", "US:AAPL"), ("Any stock", "US:ASML"), ("Any stock", "US:JPM")}

    monkeypatch.setattr(scan, "strategies", lambda m, k, retired=False: [
        base | {"spec": "strategies/n.yaml", "name": "Typo", "universe": "ndx99"},
        base | {"spec": "strategies/a.yaml", "name": "Any stock", "universe": None}])
    out = scan.scan("us", "swing")  # the typo scans nothing and is reported; the other strategy still runs
    assert {r["strategy"] for r in out["rows"]} == {"Any stock"} and any("Typo" in e and "ndx99" in e for e in out["errors"])


def test_the_us_scan_reads_the_whole_nasdaq_100(monkeypatch):
    from lemma.backtest.batch import universe_rows
    asked = []
    monkeypatch.setattr(scan, "_us_daily", lambda tickers, errors: asked.extend(tickers) or {})
    scan._universe("us", "swing", "all", ["1d"], 1.8e9, [])
    assert {s.split(":")[1] for s, _ in universe_rows("ndx100")} <= set(asked) and "JPM" in asked


def test_a_row_shows_the_exit_plan_without_changing_the_paper_target():
    from lemma.strategies.spec import load_spec as load
    spec = load("strategies/examples/ema-pullback.yaml")
    rng = np.random.default_rng(3)
    close = 100 + np.cumsum(rng.normal(0.1, 1, 400))
    df = pd.DataFrame({"open": close, "high": close + 1, "low": close - 1, "close": close, "volume": 1e6},
                      index=pd.date_range("2026-01-01", periods=400, freq="4h", tz="UTC"))
    spec.long.rules, spec.long.confluences = ["close > 0"], []
    plain = scan.evaluate(spec, df, ("long",))[0]["plan"]
    spec.exit["manage"] = {"partials": [{"at_r": 1, "pct": 50}], "breakeven_at_r": 1, "lock": [{"at_r": 2, "to_r": 1}],
                           "take_early": {"long": "rsi(close, 14) > 75", "min_r": 1}}
    plan = scan.evaluate(spec, df, ("long",))[0]["plan"]
    assert plan["targets"] == plain["targets"] and len(plan["targets"]) == 1  # PaperPanel uses targets[0]
    dist = plan["entry"] - plan["stop"]
    assert plain["tps"] == [] and plain["manage"] is None
    assert plan["tps"] == [{"r": 1.0, "pct": 50.0, "price": pytest.approx(plan["entry"] + dist)}]
    assert all(x in plan["manage"] for x in ("break-even", "SL+", "take profit early"))


def _path(last_20: float, n: int = 120, freq: str = "1h") -> pd.DataFrame:
    """Flat at 100, then `last_20` (a fraction) over the last 20 bars."""
    close = np.r_[np.full(n - 20, 100.0), 100 * (1 + last_20 * np.arange(1, 21) / 20)]
    return pd.DataFrame({"open": close, "high": close + 1, "low": close - 1, "close": close, "volume": 1e6},
                        index=pd.date_range("2026-01-01", periods=n, freq=freq, tz="UTC"))


@pytest.mark.parametrize("with_btc", [True, False])
def test_each_setup_is_compared_with_bitcoin_on_its_own_timeframe(monkeypatch, with_btc):
    from lemma.screener import hunt
    moves = {"15m": 0.01, "1h": -0.02, "4h": 0.05}
    names = ["ETHBTC", "AAA", "BBB", *(["BTC"] if with_btc else [])]  # ETHBTC is a ratio that only ends like Bitcoin
    off = {"ETHBTC": 0.30, "AAA": 0.10, "BBB": 0.20, "BTC": 0.0}
    uni = [{"symbol": f"BYBIT:{n}USDT.P", "name": n, "value": 1e9, "venues": ["bybit"]} for n in names]
    bars = {}
    for tf, move in moves.items():  # the order is whichever download ends first, so the answer cannot depend on it
        for u in uni:
            bars[(u["symbol"], tf)] = _path(move + off[u["name"]], freq=tf.replace("m", "min"))
            bars[(u["symbol"], tf)].attrs["tf"] = tf
    strats = [{"spec": f"s/{tf}", "name": tf, "tf": tf, "grade": "D", "job": None, "parsed": None} for tf in moves]
    monkeypatch.setattr(scan, "strategies", lambda m, k, retired=False: strats if retired else [])
    monkeypatch.setattr(scan, "_pump_flags", lambda *a: {})
    plan = {"entry": 100.0, "stop": 99.0, "targets": [103.0], "atr_pct": 1.0}
    monkeypatch.setattr(scan, "evaluate", lambda spec, d, sides, min_share=0.7: [
        {"side": "long", "fired": True, "share": 1.0, "met": 5, "total": 5, "missing": [], "plan": plan}])
    monkeypatch.setattr(scan, "hold_text", lambda *a: None)
    seen: dict[str, set[float]] = {}

    def spy(df, side, cfg, bench):
        seen.setdefault(df.attrs["tf"], set()).add(round(bench, 6))
        return {"flags": {}}

    monkeypatch.setattr(hunt, "confirmations", spy)
    for order in (list(bars.items()), list(bars.items())[::-1]):
        monkeypatch.setattr(scan, "_universe", lambda *a, order=order: (uni, dict(order), "x"))
        out = scan.scan("crypto", "intraday")
        assert not out["errors"]
    # without Bitcoin's candles: the median coin (BBB, 20% above the Bitcoin move) on the same timeframe
    assert seen == {tf: {round(move + (0.0 if with_btc else 0.20), 6)} for tf, move in moves.items()}


def test_idx_intraday_setups_get_the_daily_pump_flag(monkeypatch):
    from types import SimpleNamespace

    from lemma.brief import build, picks
    days = pd.date_range("2026-08-01", periods=90, freq="D")
    ctx = SimpleNamespace(dates=days, names={}, last_date=lambda: days[-1], row=lambda d: 89,
                          f={"value20": pd.DataFrame({t: np.full(90, 1e12) for t in ("PUMP", "CALM", "GONE")}, index=days)},
                          p={"raw_volume": pd.DataFrame({t: np.full(90, 1e6) for t in ("PUMP", "CALM", "GONE")}, index=days)})
    monkeypatch.setattr(build.Context, "load", classmethod(lambda cls: ctx))
    monkeypatch.setattr(picks, "_frame", lambda c, i, t, tf: _path(1.5 if t == "PUMP" else 0.02, 90, "1D"))

    def hourly(uni, tfs, now, bars, errors):
        bars.update({(u["symbol"], tf): _path(0.02) for u in uni for tf in tfs if u["symbol"] != "IDX:GONE"})

    monkeypatch.setattr(scan, "_stock_hourly", hourly)
    uni, bars, _ = scan._universe("idx", "intraday", "all", ["1h"], 0.0, [])
    assert set(scan._pump_flags("idx", "all", uni, bars)) == {"IDX:PUMP"}
    monkeypatch.setattr(scan, "evaluate", lambda *a: [])
    monkeypatch.setattr(scan, "strategies", lambda *a, **k: [
        {"spec": "s", "name": "s", "tf": "1h", "grade": "C", "job": None, "parsed": None}])
    assert scan.scan("idx", "intraday")["scanned"] == 2  # GONE has no hourly bars, so no strategy was checked on it


def test_the_watch_only_evidence_is_about_the_strategies_of_its_own_kind():
    # D-150: the swing scan became watch-only and showed the intraday strategies' evidence
    assert set(scan.WATCH_EVIDENCE) == set(scan.KINDS)
    assert "Capitulation Reversal" not in scan.WATCH_EVIDENCE["swing"]
    assert "Crash Rebound" in scan.WATCH_EVIDENCE["swing"]


def test_crypto_runs_the_best_retired_strategies_beside_a_live_one_watch_only(monkeypatch, tmp_path):
    # Rassam, 2026-12-13: the screener came back empty because each crypto kind's only live strategy is an event rule;
    # the retired ones (D or better) now always run beside it, and only their rows are watch only
    _retired_only(monkeypatch, tmp_path, {"old": ("C", 60.0), "bad": ("F", 90.0)})
    from lemma.screener import hunt
    (tmp_path / "strategies/live.yaml").write_text(
        "name: live\nmarket: crypto\nsymbols: [BINANCE:BTCUSDT]\ntimeframe: 1h\nkind: intraday\nstatus: backtesting\n"
        "long: {rules: ['close > open']}\nexit: {stop: {type: percent, value: 2}, target: {type: rr, value: 2}}\n")
    old = hunt.strategies_for("crypto", [], True)
    live = [{"spec": "strategies/live.yaml", "name": "live", "tf": "1h", "grade_info": {"grade": "B", "score": 70.0}}]
    monkeypatch.setattr(hunt, "strategies_for", lambda market, grades, retired=False: old if retired else live)
    rng = np.random.default_rng(1)
    close = 100 + np.cumsum(rng.normal(0, 1, 300))
    idx = pd.date_range("2026-01-01", periods=300, freq="1h", tz="UTC")
    df = pd.DataFrame({"open": close, "high": close + 1, "low": close - 1, "close": close, "volume": 1e6}, index=idx)
    uni = [{"symbol": "BYBIT:AAAUSDT.P", "name": "AAAUSDT", "value": 1e9, "venues": ["bybit"]}]
    monkeypatch.setattr(scan, "_universe", lambda m, k, v, tfs, *a: (uni, {(uni[0]["symbol"], tf): df.copy() for tf in tfs}, "x"))
    monkeypatch.setattr(scan, "_pump_flags", lambda *a: {})
    plan = {"entry": 100.0, "stop": 99.0, "targets": [103.0], "atr_pct": 1.0}
    monkeypatch.setattr(scan, "evaluate", lambda spec, d, sides, min_share=0.7: [
        {"side": "long", "fired": True, "share": 1.0, "met": 5, "total": 5, "missing": [], "plan": plan}])
    out = scan.scan("crypto", "intraday")
    assert not out["watch_only"] and [(s["name"], s["watch"]) for s in out["strategies"]] == [("live", False), ("old", True)]
    by = {r["strategy"]: r for r in out["rows"]}
    assert set(by) == {"live", "old"} and not by["live"]["watch_only"] and by["old"]["watch_only"]
    assert by["old"]["grade"] in "DF" and "retired strategy runs beside the live ones" in out["note"]


def test_crypto_lists_at_60_percent_and_an_event_rule_only_when_it_fires(monkeypatch, tmp_path):
    # Rassam, 2026-12-13: "60%, event rules excluded"; IDX and US keep 70%
    _retired_only(monkeypatch, tmp_path, {"old": ("F", 40.0), "older-v2": ("F", 20.0), "older": ("F", 30.0)})
    from lemma.screener import hunt
    retired = scan.strategies("crypto", "intraday", retired=True)
    assert [(s["name"], s["grade"]) for s in retired] == [("old", "F"), ("older", "F")]  # none D or better: the best of the rest
    (tmp_path / "strategies/event.yaml").write_text(
        "name: event\nmarket: crypto\nsymbols: [BINANCE:BTCUSDT]\ntimeframe: 1h\nkind: intraday\nstatus: backtesting\n"
        "long: {rules: ['close > open']}\nexit: {stop: {type: percent, value: 2}, target: {type: rr, value: 2}}\n")
    old = hunt.strategies_for("crypto", [], True)
    live = [{"spec": "strategies/event.yaml", "name": "event", "tf": "1h", "grade_info": {"grade": "B", "score": 70.0}}]
    monkeypatch.setattr(hunt, "strategies_for", lambda market, grades, retired=False: old if retired else live)
    monkeypatch.setattr(scan, "EVENT_RULES", {"strategies/event.yaml"})
    idx = pd.date_range("2026-01-01", periods=300, freq="1h", tz="UTC")
    close = 100 + np.cumsum(np.random.default_rng(1).normal(0, 1, 300))
    df = pd.DataFrame({"open": close, "high": close + 1, "low": close - 1, "close": close, "volume": 1e6}, index=idx)
    uni = [{"symbol": "BYBIT:AAAUSDT.P", "name": "AAAUSDT", "value": 1e9, "venues": ["bybit"]}]
    monkeypatch.setattr(scan, "_universe", lambda m, k, v, tfs, *a: (uni, {(uni[0]["symbol"], tf): df.copy() for tf in tfs}, "x"))
    monkeypatch.setattr(scan, "_pump_flags", lambda *a: {})
    plan = {"entry": 100.0, "stop": 99.0, "targets": [103.0], "atr_pct": 1.0}
    bars = []
    monkeypatch.setattr(scan, "evaluate", lambda spec, d, sides, min_share=0.7: bars.append(min_share) or [
        {"side": "long", "fired": False, "share": 0.6, "met": 3, "total": 5, "missing": ["a", "b"], "plan": plan}])
    out = scan.scan("crypto", "intraday")
    assert set(bars) == {0.6} and out["min_share"] == 0.6
    assert [r["strategy"] for r in out["rows"]] == ["old", "older"] and all(r["watch_only"] for r in out["rows"])
    assert [r["strategy_grade"] for r in out["rows"]] == ["F", "F"]  # an F strategy stays F, labelled


def test_a_long_whose_stop_would_sit_at_or_under_zero_is_not_listed(tmp_path):
    # D-194: POWERUSDT was listed with a stop of -0.0143; a stop distance as big as the price is no stop
    p = tmp_path / "s.yaml"
    p.write_text(YAML.replace("stop: {type: atr, length: 14, mult: 1.0}", "stop: {type: percent, value: 120}"))
    assert scan.evaluate(load_spec(p), _bars(), ("long",)) == []
    p.write_text(YAML.replace("stop: {type: atr, length: 14, mult: 1.0}", "stop: {type: percent, value: 60}"))
    assert [c["side"] for c in scan.evaluate(load_spec(p), _bars(), ("long",))] == ["long"]


def test_the_crypto_listing_leaves_out_stablecoins_gold_and_ratio_contracts(monkeypatch):
    from lemma.screener import crypto

    class Api:
        def tickers(self):
            return {s: {"last": 1.0, "vol_1d": 1e6} for s in ("BTCUSDT", "ETHUSDT", "ETHBTCUSDT", "USDEUSDT", "PAXGUSDT", "JUPUSDT")}

        def perps(self):
            return list(self.tickers())
    monkeypatch.setattr(crypto, "_apis", {"binance": Api(), "bybit": Api()})
    rows, counts, _errors = crypto.listing("all")
    assert sorted(r["ticker"] for r in rows) == ["BTCUSDT", "ETHUSDT", "JUPUSDT"] and counts == {"binance": 3, "bybit": 3}


def test_a_crypto_stop_wider_than_any_its_backtest_took_is_not_listed(monkeypatch, tmp_path):
    # D-194: Donchian near misses came with 56-93% stops; its 224 backtest trades never had one wider than 47.5%
    _retired_only(monkeypatch, tmp_path, {})
    from lemma.backtest import batch
    from lemma.screener import hunt
    (tmp_path / "strategies/live.yaml").write_text(
        "name: live\nmarket: crypto\nsymbols: [BINANCE:BTCUSDT]\ntimeframe: 1h\nkind: intraday\nstatus: backtesting\n"
        "long: {rules: ['close > open']}\nshort: {rules: ['close < open']}\n"
        "exit: {stop: {type: percent, value: 2}, target: {type: rr, value: 2}}\n")
    live = [{"spec": "strategies/live.yaml", "name": "live", "tf": "1h",
             "grade_info": {"grade": "B", "score": 70.0, "results": [{"id": "a" * 12}]}}]
    monkeypatch.setattr(hunt, "strategies_for", lambda market, grades, retired=False: [] if retired else live)
    monkeypatch.setattr(batch, "get_trades", lambda job: {"trades": [{"entry": 100.0, "stop": 90.0}, {"entry": 50.0, "stop": 48.0}]})
    idx = pd.date_range("2026-01-01", periods=300, freq="1h", tz="UTC")
    close = 100 + np.cumsum(np.random.default_rng(1).normal(0, 1, 300))
    df = pd.DataFrame({"open": close, "high": close + 1, "low": close - 1, "close": close, "volume": 1e6}, index=idx)
    uni = [{"symbol": "BYBIT:AAAUSDT.P", "name": "AAAUSDT", "value": 1e9, "venues": ["bybit"]}]
    monkeypatch.setattr(scan, "_universe", lambda m, k, v, tfs, *a: (uni, {(uni[0]["symbol"], tf): df.copy() for tf in tfs}, "x"))
    monkeypatch.setattr(scan, "_pump_flags", lambda *a: {})
    near, far = ({"entry": 100.0, "stop": s, "targets": [100 + 3 * (100 - s)], "atr_pct": 1.0} for s in (90.0, 89.0))
    monkeypatch.setattr(scan, "evaluate", lambda spec, d, sides, min_share=0.7: [
        {"side": "long", "fired": True, "share": 1.0, "met": 1, "total": 1, "missing": [], "plan": near},
        {"side": "long", "fired": True, "share": 1.0, "met": 1, "total": 1, "missing": [], "plan": far}])
    rows = scan.scan("crypto", "intraday")["rows"]
    assert [r["plan"]["stop"] for r in rows] == [90.0]  # a 10% stop was tested; 11% never was
