import dataclasses
import json
import os
import time
from datetime import date

import pandas as pd
import pytest
from fastapi.testclient import TestClient

import edgewise.api.app as api
from edgewise.backtest import batch, engine, report, service
from edgewise.data.market import DataError, synthetic
from edgewise.strategies.spec import load_spec

SPEC = "strategies/examples/ema-pullback.yaml"  # time_stop_bars 40, long and short, crypto market
GATES = {"min_trades": 100, "min_profit_factor": 1.3, "min_expectancy_r": 0.15}


def daily(name: str, n: int = 900) -> pd.DataFrame:
    return synthetic(name, "1d", n=n, start="2022-01-03")


def hourly(name: str, days: int = 150) -> pd.DataFrame:
    """7 bars per Jakarta weekday (09, 10, 11, 13, 14, 15, 16 local), stamped in UTC like Yahoo's."""
    stamps = [d + pd.Timedelta(hours=h) for d in pd.bdate_range("2025-01-06", periods=days, tz="UTC")
              for h in (2, 3, 4, 6, 7, 8, 9)]
    df = synthetic(name, "1h", n=len(stamps))
    df.index = pd.DatetimeIndex(stamps, name="time")
    return df


@pytest.fixture
def sandbox(tmp_path, monkeypatch):
    monkeypatch.setattr(report, "VAULT_BT", tmp_path / "vault")
    monkeypatch.setattr(service, "API_RESULTS", tmp_path / "api")
    monkeypatch.setattr(batch, "BATCH_DIR", tmp_path / "batch")
    monkeypatch.setattr(batch, "DETACH", False)  # in a thread, so the fake data loaders apply
    batch._JOBS.clear()
    yield tmp_path
    batch._JOBS.clear()


def feed(monkeypatch, frames: dict) -> None:
    def load(symbol, tf, start=None, end=None, use_cache=True):
        v = frames[symbol]
        if isinstance(v, Exception):
            raise v
        return v
    monkeypatch.setattr(batch, "load_ohlcv", load)


def wait(job_id: str, timeout: float = 90.0) -> dict:
    t = time.time()
    while (job := batch.get_job(job_id))["status"] == "running":
        assert time.time() - t < timeout, "job did not finish"
        time.sleep(0.05)
    return job


# ── modes, costs, bars ───────────────────────────────────────
def test_time_stop_is_the_smaller_of_the_strategy_and_the_mode_cap():
    spec = load_spec(SPEC)
    assert spec.exit["time_stop_bars"] == 40
    assert batch.stock_spec(spec, "swing", "IDX:BBRI", 60).exit["time_stop_bars"] == 40   # own is shorter
    assert batch.stock_spec(spec, "intraday", "IDX:BBRI", 21).exit["time_stop_bars"] == 21  # cap is shorter
    open_ended = dataclasses.replace(spec, exit={**spec.exit, "time_stop_bars": None})
    assert batch.stock_spec(open_ended, "swing", "IDX:BBRI", 60).exit["time_stop_bars"] == 60


def test_every_stock_gets_idx_costs_long_only_on_an_idr_account_and_the_spec_is_untouched():
    spec = dataclasses.replace(load_spec(SPEC), costs={"fee_pct": 0.5, "slippage_bps": 99, "lot_size": 0})
    s = batch.stock_spec(spec, "swing", "IDX:BBRI", 60)
    assert engine.Costs.from_spec(s) == engine.Costs(0.15, 0.25, 10.0, 100.0, 0.0, 1.0)  # one tick a side (D-182)
    c = engine.Costs.from_spec(s)
    assert c.slip(6325.0) == 25 / 6325 and c.slip(300.0) == 2 / 300  # the tick of each price band, not 10 bps
    assert c.scaled(2).slip(6325.0) == 50 / 6325
    assert (s.market, s.symbols, s.timeframe, s.short) == ("idx", ["IDX:BBRI"], "1d", None)
    assert batch.stock_spec(spec, "intraday", "IDX:BBRI", 21).timeframe == "1h"
    assert s.risk["initial_equity"] == batch.IDX_EQUITY
    assert (spec.market, spec.timeframe, spec.exit["time_stop_bars"], spec.risk["initial_equity"]) == \
        ("crypto", "4h", 40, 10_000)
    assert spec.short is not None and spec.costs == {"fee_pct": 0.5, "slippage_bps": 99, "lot_size": 0}


def test_bars_per_day_is_measured_from_the_data():
    assert batch.bars_per_day(hourly("a", days=30)) == 7
    assert batch.bars_per_day(daily("a", n=50)) == 1


def test_a_forming_bar_is_dropped():
    d = pd.DataFrame({"close": [1.0, 2.0]}, index=pd.DatetimeIndex(["2026-11-23", "2026-11-24"], tz="UTC"))
    ts = pd.Timestamp
    assert len(batch.closed_bars(d, "1d", ts("2026-11-24 05:00", tz="UTC"))) == 1  # 12:00 Jakarta, session open
    assert len(batch.closed_bars(d, "1d", ts("2026-11-24 10:00", tz="UTC"))) == 2  # 17:00 Jakarta, closed
    assert len(batch.closed_bars(d, "1d", ts("2026-11-25 02:00", tz="UTC"))) == 2
    h = pd.DataFrame({"close": [1.0, 2.0]}, index=pd.DatetimeIndex(["2026-11-24 08:00", "2026-11-24 09:00"], tz="UTC"))
    assert len(batch.closed_bars(h, "1h", ts("2026-11-24 09:30", tz="UTC"))) == 1
    assert len(batch.closed_bars(h, "1h", ts("2026-11-24 10:00", tz="UTC"))) == 2
    # US: the daily bar closes 16:00 New York (21:00 UTC in November), counted closed from 16:30
    assert len(batch.closed_bars(d, "1d", ts("2026-11-24 20:00", tz="UTC"), market="us")) == 1  # 15:00 NY, open
    assert len(batch.closed_bars(d, "1d", ts("2026-11-24 22:00", tz="UTC"), market="us")) == 2  # 17:00 NY, closed


def test_effective_start():
    assert batch.effective_start("swing", None) == "2018-01-01"
    assert batch.effective_start("swing", "2020-05-01") == "2020-05-01"
    today = date(2026, 11, 25)
    floor = "2024-12-05"  # 720 days earlier
    assert batch.effective_start("intraday", None, today) == floor
    assert batch.effective_start("intraday", "2019-01-01", today) == floor      # Yahoo would refuse it
    assert batch.effective_start("intraday", "2026-06-01", today) == "2026-06-01"


# ── universe ─────────────────────────────────────────────────
def test_universe_lq45_and_explicit_symbols():
    rows, label = batch.resolve_universe(None, None)
    assert label == "LQ45" and len(rows) == 45 and rows[0][0].startswith("IDX:") and rows[0][1]
    rows, label = batch.resolve_universe("lq45", ["idx:bbri", "IDX:BBRI", " IDX:GOTO "])
    assert label == "custom" and [s for s, _ in rows] == ["IDX:BBRI", "IDX:GOTO"]
    assert dict(rows)["IDX:BBRI"].startswith("Bank Rakyat")  # names come from the LQ45 file when known


def test_universe_ndx100_and_nasdaq_symbols():
    rows, label = batch.resolve_universe("ndx100", None)
    assert label == "Nasdaq-100" and 95 <= len(rows) <= 105 and all(s.startswith("NASDAQ:") for s, _ in rows)
    rows, label = batch.resolve_universe(None, ["nasdaq:aapl", "NASDAQ:NVDA"])
    assert label == "custom" and dict(rows)["NASDAQ:AAPL"] == "Apple Inc."
    s = batch.stock_spec(load_spec(SPEC), "swing", "NASDAQ:AAPL", 60)
    assert s.market == "us" and s.short is None and s.risk["initial_equity"] == batch.MARKETS["us"]["equity"]


@pytest.mark.parametrize("universe,symbols", [
    (None, ["BBRI"]), (None, ["NYSE:JPM"]), (None, ["IDX:BBRI", "NASDAQ:AAPL"]), (None, ["IDX:"]),
    (None, ["IDX:../x"]), (None, []), (None, [f"IDX:A{i:03d}" for i in range(61)]), ("sp500", None)])
def test_bad_universe_input_is_refused(universe, symbols):
    with pytest.raises(batch.BatchInputError):
        batch.resolve_universe(universe, symbols)


def test_sixty_symbols_is_allowed():
    rows, _ = batch.resolve_universe(None, [f"IDX:A{i:03d}" for i in range(60)])
    assert len(rows) == 60


# ── aggregation ──────────────────────────────────────────────
def row(sym, trades=0, exp=None, win=None, pf=None, error=None):
    return {"symbol": sym, "name": "", "trades": trades, "expectancy_r": exp, "win_rate_pct": win,
            "profit_factor": pf, "result_id": f"id-{sym}", "error": error}


def test_summary_math():
    rows = [row("A", 4, 0.5, 75, 4.0), row("B", 2, -0.25, 50, 0.5), row("C"), row("D", error="no data")]
    pools = {"A": {"r": [1.0, 1.0, -1.0, 1.0], "wins": 3}, "B": {"r": [-1.0, 0.5], "wins": 1}, "C": {"r": [], "wins": 0}}
    s = batch.summarize(rows, pools, GATES)
    assert (s["stocks_total"], s["stocks_tested"], s["stocks_error"]) == (4, 3, 1)
    assert (s["stocks_with_trades"], s["stocks_positive"], s["positive_share_pct"]) == (2, 1, 50.0)
    assert s["median_expectancy_r"] == 0.125                      # median of 0.5 and -0.25
    assert s["pooled_trades"] == 6 and s["pooled_expectancy_r"] == 0.25   # (1+1-1+1-1+0.5)/6
    assert s["pooled_win_rate_pct"] == 66.7                       # 4 of 6
    assert s["pooled_profit_factor_r"] == 1.75                    # 3.5 won / 2.0 lost
    assert [r["symbol"] for r in s["best"]] == ["A"] and s["worst"] == []  # B has 2 trades: under the ranking floor
    assert s["verdict"].startswith("works on 1 of 2 stocks with trades (3 tested); pooled OOS expectancy +0.25R over 6")
    assert "too few trades" in s["verdict"] and s["verdict_word"] == "iterate"
    assert s["pooled_gates"]["min_trades"] == {"threshold": 100, "value": 6, "pass": False}


def test_per_trade_percent_and_liquid_subset():
    t = pd.DataFrame({"entry": [100.0, 200.0, 50.0], "qty": [10, 5, 0], "pnl": [150.0, -50.0, 1.0]})
    pct = batch.trade_pct(t)
    assert pct == [15.0, -5.0]                                   # pnl / money put in; a zero-size row is skipped
    assert batch.pct_stats(pct, 10.0) == {"avg_trade_pct": 5.0, "avg_win_pct": 15.0, "hit_min_pct": 50.0}
    assert batch.pct_stats([], 10.0) == {"avg_trade_pct": None, "avg_win_pct": None, "hit_min_pct": None}
    rows = [row("A", 2, 0.5) | {"value_traded": 9e9}, row("B", 2, -0.5) | {"value_traded": 1e8}]
    pools = {"A": {"r": [1.0, 0.0], "wins": 1, "pct": [12.0, 0.5]}, "B": {"r": [-1.0, 0.0], "wins": 0, "pct": [-6.0, 1.0]}}
    s = batch.summarize(rows, pools, GATES, min_gain=10.0, liquid=5e9)
    assert (s["pooled_avg_trade_pct"], s["pooled_avg_win_pct"], s["pooled_hit_min_pct"]) == (1.88, 4.5, 25.0)
    assert (s["liquid_stocks"], s["liquid_trades"], s["liquid_expectancy_r"]) == (1, 2, 0.5)


def test_universe_all_idx_uses_the_brief_listing(monkeypatch):
    import edgewise.brief.data as brief_data
    monkeypatch.setattr(brief_data, "universe", lambda: [{"ticker": "BBCA", "name": "PT Bank Central Asia Tbk"},
                                                         {"ticker": "x-bad", "name": ""}])
    rows, label = batch.resolve_universe("idx_all", None)
    assert label == "All IDX" and rows == [("IDX:BBCA", "PT Bank Central Asia Tbk")]  # a malformed ticker is dropped


def test_summary_best_and_worst_do_not_overlap():
    rows = [row(f"S{i}", 5, e) for i, e in enumerate([0.9, 0.8, 0.7, 0.6, 0.5, 0.4, 0.3, 0.2, 0.1, -0.1, -0.2])]
    s = batch.summarize(rows, {r["symbol"]: {"r": [r["expectancy_r"]] * 5, "wins": 2} for r in rows}, GATES)
    assert [r["symbol"] for r in s["best"]] == ["S0", "S1", "S2", "S3", "S4"]
    assert [r["symbol"] for r in s["worst"]] == ["S10", "S9", "S8", "S7", "S6"]  # worst first


def test_summary_verdict_words():
    def run(r, gates):
        return batch.summarize([row("A", len(r), sum(r) / len(r))], {"A": {"r": r, "wins": sum(x > 0 for x in r)}}, gates)
    neg = run([-1.0, 0.5, -1.0], GATES)
    assert neg["verdict"].endswith("no edge (thin sample, the gate needs 100 trades)")
    assert run([-1.0] * 5 + [0.5] * 2, {**GATES, "min_trades": 5})["verdict_word"] == "reject"
    low = run([0.2, -0.1, 0.1, 0.0, 0.1, -0.1], {**GATES, "min_trades": 5})
    assert "positive but below the gates" in low["verdict"] and low["verdict_word"] == "reject"
    good = run([2.0, -1.0, 2.0, -1.0, 2.0, 2.0], {**GATES, "min_trades": 5})
    assert "clears the pooled expectancy and profit-factor gates; not an edge until" in good["verdict"]
    assert good["verdict_word"] == "iterate"


def test_summary_with_nothing_to_judge():
    assert "nothing to judge" in batch.summarize([row("A")], {"A": {"r": [], "wins": 0}}, GATES)["verdict"]
    dead = batch.summarize([row("A", error="x"), row("B", error="y")], {}, GATES)
    assert dead["verdict"].startswith("no stock could be tested") and dead["pooled_trades"] == 0
    assert dead["pooled_expectancy_r"] is None and dead["best"] == []


# ── jobs ─────────────────────────────────────────────────────
def test_job_lifecycle_saves_results_report_and_survives_a_reload(sandbox, monkeypatch):
    feed(monkeypatch, {"IDX:AAA": daily("AAA"), "IDX:BBB": daily("BBB"), "IDX:CCC": DataError("no data from yfinance"),
                       "IDX:DDD": daily("DDD", n=50)})
    seen: list = []
    real = service.run_backtest

    def spy(spec, symbol, df, oos=0.3, write_report=True):
        seen.append((spec, symbol, write_report))
        return real(spec, symbol, df, oos, write_report)
    monkeypatch.setattr(service, "run_backtest", spy)
    spec = load_spec(SPEC)
    universe = [("IDX:AAA", "Alpha Tbk."), ("IDX:BBB", "Beta Tbk."), ("IDX:CCC", ""), ("IDX:DDD", "")]
    job_id = batch.start_job(spec, "swing", universe, "custom", oos=0.3)
    job = wait(job_id)

    assert job["status"] == "done" and job["error"] is None and (job["done"], job["total"]) == (4, 4)
    assert (job["mode"], job["tf"], job["start"], job["oos"]) == ("swing", "1d", "2018-01-01", 0.3)
    assert job["costs"] == {"buy_fee_pct": 0.15, "sell_fee_pct": 0.25, "slippage_bps": 10.0, "lot_size": 100.0,
                           "funding_pct_8h": 0.0, "slippage_ticks": 1.0}  # no funding on IDX; one tick a side
    rows = {r["symbol"]: r for r in job["rows"]}
    assert [r["symbol"] for r in job["rows"]] == ["IDX:AAA", "IDX:BBB", "IDX:CCC", "IDX:DDD"]  # universe order
    assert rows["IDX:CCC"]["error"] == "no data from yfinance" and rows["IDX:CCC"]["result_id"] is None
    assert "only 50 1d bars" in rows["IDX:DDD"]["error"] and rows["IDX:DDD"]["bars"] == 50
    assert {s for _, s, _ in seen} == {"IDX:AAA", "IDX:BBB"}  # the failed and the short stock never reach the engine
    assert all(not w for _, _, w in seen)  # no per-stock vault notes
    for s, _, _ in seen:
        assert s.exit["time_stop_bars"] == 40 and s.market == "idx"  # min(own 40, cap 60)
    ok = rows["IDX:AAA"]
    assert ok["error"] is None and ok["name"] == "Alpha Tbk." and ok["bars"] == 900 and ok["time_stop_bars"] == 40
    assert 0 <= ok["gates_passed"] <= ok["gates_total"] == 6 and ok["period"]
    assert job["summary"]["stocks_tested"] == 2 and job["summary"]["stocks_error"] == 2
    assert job["summary"]["pooled_trades"] == sum(r["trades"] for r in rows.values())

    full = service.read_result(ok["result_id"])  # the tester opens it by id
    assert full["id"] == ok["result_id"] and full["id"].startswith(f"batch.{job_id}.") and full["tf"] == "1d"
    assert full["costs"]["lot_size"] == 100.0 and full["batch"]["job_id"] == job_id and full["batch"]["long_only"]
    assert {"cut", "spec", "synthetic"} <= full.keys()  # what the Monte Carlo route reads
    assert all({"r", "entry_time"} <= t.keys() for t in full["trades"])
    assert full["trades"] == [] or all(t["side"] == "long" for t in full["trades"])
    assert service.list_results() == []  # batch members stay out of the Saved tests list
    assert not list((sandbox / "api").glob("*.json"))

    note = next((sandbox / "vault").glob("*.md"))
    assert job["report"] == str(note) and note.name.endswith(" EMA Pullback (example) IDX custom swing.md")
    text = note.read_text(encoding="utf-8")
    assert "Survivorship bias" in text and "Slippage is 1 tick (fraksi harga) a fill" in text
    assert "buy 0.15% / sell 0.25% / slippage 1 tick" in text and "IDX:CCC: no data from yfinance" in text
    assert len(list((sandbox / "vault").glob("*.md"))) == 1

    batch._JOBS.clear()  # a server reload: the finished job comes back from disk
    assert batch.get_job(job_id) == json.loads((sandbox / "batch" / f"{job_id}.json").read_text(encoding="utf-8"))
    listed = batch.list_jobs()
    assert [j["job_id"] for j in listed] == [job_id] and listed[0]["verdict"] == job["summary"]["verdict"]
    assert batch.get_job("0" * 12) is None and batch.get_job("../etc") is None


def test_intraday_job_uses_hourly_bars_a_three_week_cap_and_a_one_week_soft_exit(sandbox, monkeypatch):
    feed(monkeypatch, {"IDX:AAA": hourly("AAA")})
    seen: list = []
    real = service.run_backtest
    monkeypatch.setattr(service, "run_backtest", lambda s, *a, **k: (seen.append(s), real(s, *a, **k))[1])
    job = wait(batch.start_job(load_spec(SPEC), "intraday", [("IDX:AAA", "")], "custom"))
    assert job["status"] == "done" and job["tf"] == "1h" and job["cap_days"] == 15 and job["soft_days"] == 5
    assert job["start"] >= batch.effective_start("intraday", None)
    # hard cap min(own 40, 15 days x 7 bars) keeps the strategy's own 40; the soft exit is 5 days x 7 bars
    assert seen[0].timeframe == "1h" and seen[0].exit["time_stop_bars"] == 40 and seen[0].exit["soft_time_stop_bars"] == 35
    assert job["rows"][0]["bars"] == 1050 and job["rows"][0]["time_stop_bars"] == 40


def test_a_job_where_every_stock_fails_ends_in_error(sandbox, monkeypatch):
    feed(monkeypatch, {"IDX:AAA": DataError("no data"), "IDX:BBB": DataError("no data")})
    job = wait(batch.start_job(load_spec(SPEC), "swing", [("IDX:AAA", ""), ("IDX:BBB", "")], "custom"))
    assert job["status"] == "error" and job["error"] == "No stock could be tested. First error: no data"
    assert job["done"] == 2 and job["summary"]["verdict"].startswith("no stock could be tested")
    assert job["report"] and batch.get_job(job["job_id"])["status"] == "error"  # failures get a note too


def test_a_source_outage_stops_the_batch_instead_of_asking_every_stock(sandbox, monkeypatch):
    from edgewise.data.market import SourceDown
    asked: list[str] = []

    def load(symbol, tf, start=None, end=None, use_cache=True):
        asked.append(symbol)
        time.sleep(0.05)  # a real refusal takes a round trip; the cancel lands inside it
        raise SourceDown("Yahoo refused or could not be reached (YFRateLimitError)")
    monkeypatch.setattr(batch, "load_ohlcv", load)
    universe = [(f"IDX:A{i:03d}", "") for i in range(200)]
    job = wait(batch.start_job(load_spec(SPEC), "swing", universe, "custom"))
    assert job["status"] == "error" and job["error"].startswith("Stopped after 0 of 200 stocks: Yahoo refused")
    assert len(asked) <= 3 * batch.MAX_WORKERS  # the queued stocks were cancelled, not fetched
    assert job["finished"]


def test_a_crash_in_the_worker_is_reported_not_lost(sandbox, monkeypatch):
    feed(monkeypatch, {"IDX:AAA": daily("AAA")})
    monkeypatch.setattr(batch, "summarize", lambda *a, **k: 1 / 0)
    job = wait(batch.start_job(load_spec(SPEC), "swing", [("IDX:AAA", "")], "custom"))
    assert job["status"] == "error" and job["error"].startswith("ZeroDivisionError") and job["finished"]


# ── routes ───────────────────────────────────────────────────
@pytest.fixture
def client(sandbox):
    return TestClient(api.app)


def test_route_rejects_bad_input(client):
    ok = {"spec": SPEC, "mode": "swing"}
    for spec in ("strategies/nope.yaml", "../pyproject.toml", "/etc/passwd", "strategies/_template.yaml"):
        assert client.post("/api/backtests/batch", json={**ok, "spec": spec}).status_code == 400
    assert client.post("/api/backtests/batch", json={**ok, "symbols": ["BBRI"]}).status_code == 400
    assert client.post("/api/backtests/batch", json={**ok, "symbols": ["FX:EURUSD"]}).status_code == 400  # forex has no batch market
    assert client.post("/api/backtests/batch", json={**ok, "symbols": []}).status_code == 400
    r = client.post("/api/backtests/batch", json={**ok, "symbols": [f"IDX:A{i:03d}" for i in range(61)]})
    assert r.status_code == 400 and "too many" in r.json()["detail"]
    assert client.post("/api/backtests/batch", json={**ok, "universe": "sp500"}).status_code == 400
    assert client.post("/api/backtests/batch", json={**ok, "mode": "weekly"}).status_code == 422
    assert client.post("/api/backtests/batch", json={**ok, "start": "2024-13-45"}).status_code == 422
    assert client.post("/api/backtests/batch", json={**ok, "oos": 1.5}).status_code == 422
    assert client.post("/api/backtests/batch", json={"spec": SPEC}).status_code == 422
    assert client.get("/api/backtests/batch/" + "0" * 12).status_code == 404
    assert client.get("/api/backtests/batch/not-an-id").status_code == 404
    assert batch._JOBS == {}  # nothing was started


def test_route_runs_a_job_and_serves_progress_and_the_list(client, monkeypatch):
    feed(monkeypatch, {"IDX:AAA": daily("AAA"), "IDX:BBB": DataError("no data")})
    r = client.post("/api/backtests/batch", json={"spec": SPEC, "mode": "swing", "symbols": ["IDX:AAA", "IDX:BBB"]},
                    headers={"Origin": "http://localhost:5173"})
    assert r.status_code == 200 and set(r.json()) == {"job_id"}
    job_id = r.json()["job_id"]
    t = time.time()
    while (job := client.get(f"/api/backtests/batch/{job_id}").json())["status"] == "running":
        assert time.time() - t < 90
        time.sleep(0.05)
    assert set(job) >= {"job_id", "spec", "name", "mode", "tf", "status", "done", "total", "rows", "summary",
                        "report", "started", "finished", "error"}
    assert job["spec"] == SPEC and job["name"] == "EMA Pullback (example)" and job["status"] == "done"
    assert (job["done"], job["total"]) == (2, 2) and isinstance(job["started"], int)
    assert client.get(f"/api/backtests/{job['rows'][0]['result_id']}").json()["tf"] == "1d"  # opens in the tester
    listing = client.get("/api/backtests/batch").json()["jobs"]  # not captured by /api/backtests/{id}
    assert [j["job_id"] for j in listing] == [job_id]
    assert set(listing[0]) == {"job_id", "spec", "name", "market", "filter", "mode", "tf", "universe", "status", "done",
                               "total", "verdict", "verdict_word", "gates_passed", "gates_total", "pooled_trades",
                               "pooled_expectancy_r", "started", "finished"}
    assert listing[0]["filter"] == "clean"                # the default: junk bars skipped
    assert listing[0]["market"] == "idx"
    d = job["detail"]                                     # pooled gates like a single backtest, plus the analysis
    assert set(d["gates"]) >= {"min_trades", "min_expectancy_r"} and d["verdict"] in {"forward-test", "iterate", "reject"}
    tr = client.get(f"/api/backtests/batch/{job_id}/trades").json()["trades"]
    assert len(tr) == d["stats"]["oos"]["trades"] and all({"symbol", "pct", "r", "mfe_r", "mae_r"} <= set(t) for t in tr)
    mc = client.get(f"/api/backtests/batch/{job_id}/monte-carlo?scope=all&runs=200")
    assert mc.status_code == 200 and mc.json()["scope"] == "all"
    assert client.get("/api/backtests/batch/000000000000/trades").status_code == 404
    mine = client.get(f"/api/backtests/batch?spec={SPEC}").json()["jobs"]   # one strategy's history
    assert [j["job_id"] for j in mine] == [job_id] and mine[0]["gates_total"] == len(d["gates"])
    assert mine[0]["verdict_word"] == d["verdict"] and "pooled_expectancy_r" in mine[0]
    assert client.get("/api/backtests/batch?spec=strategies/none.yaml").json()["jobs"] == []
    from edgewise.strategies import catalog
    row = next(r for r in catalog.catalog() if r["path"] == SPEC)
    assert row["latest_batch"]["job_id"] == job_id     # the strategy list shows the stock run, not "not tested"
    assert client.get("/api/backtests").json() == {"backtests": []}


def test_a_foreign_origin_cannot_start_a_job(client):
    r = client.post("/api/backtests/batch", json={"spec": SPEC, "mode": "swing"}, headers={"Origin": "https://evil.example"})
    assert r.status_code == 403 and batch._JOBS == {}


def test_detail_pools_gates_and_breakdowns():
    """Gates run through metrics.gates on pooled figures; buckets and the equity path follow the OOS trades."""
    def tr(sym, day, r, pct, bars, reason, entry=300.0, value=6e9):
        t0 = int(pd.Timestamp(f"2025-01-{day:02d}", tz="UTC").timestamp())
        return {"symbol": sym, "entry_time": t0, "exit_time": t0 + 86400 * bars, "entry": entry, "exit": entry,
                "pct": pct, "r": r, "bars": bars, "reason": reason, "mfe_r": max(r, 0.5), "mae_r": min(r, -0.2),
                "value_traded": value}
    rows = [row("IDX:A", 2, 0.5), row("IDX:B", 1, -1.0), row("IDX:C", error="no data")]
    pools = {"IDX:A": {"trades": [tr("IDX:A", 6, 2.0, 15.0, 8, "target"), tr("IDX:A", 7, -1.0, -5.0, 3, "stop")],
                       "is_r": [1.0, 0.0], "x2": (0.4, 10)},
             "IDX:B": {"trades": [tr("IDX:B", 8, -1.0, -6.0, 1, "stop", entry=150.0, value=5e8)],
                       "is_r": [0.5], "x2": (-0.2, 10)}}
    info, trades, is_r = batch.detail(rows, pools, "swing", "idx", 1.0)
    assert sorted(is_r) == [0.0, 0.5, 1.0]
    assert [t["symbol"] for t in trades] == ["IDX:B", "IDX:A", "IDX:A"]       # exit order
    o = info["stats"]["oos"]
    assert (o["trades"], o["expectancy_r"], o["win_rate_pct"], o["profit_factor"]) == (3, 0.0, 33.3, 1.0)
    assert info["stats"]["is"]["expectancy_r"] == 0.5 and info["stats"]["x2_expectancy_r"] == 0.1
    assert set(info["gates"]) == {"min_trades", "min_profit_factor", "max_drawdown_pct", "min_expectancy_r",
                                  "min_oos_to_is_ratio", "must_survive_2x_costs"}
    assert info["verdict"] == "iterate" and len(info["equity"]) == 3          # min_trades fails: not enough evidence
    b = info["breakdown"]
    assert [(x["label"], x["trades"]) for x in b["reason"]] == [("stop", 2), ("target", 1)]
    assert [x["label"] for x in b["price"]] == ["< 200", "200-500"]
    assert [x["label"] for x in b["hold"]] == ["1-5", "6-20"] and sum(h["trades"] for h in info["r_hist"]) == 3



# ── the junk filter (backtest/pumps.py) ──────────────────────
def test_filter_rules_join_the_entry_rules_and_catch_a_pump():
    from edgewise.backtest import pumps
    from edgewise.strategies.expr import Evaluator
    rules = pumps.filter_rules("idx")
    assert rules[0] == "close >= 5" and any(r.startswith("not (") for r in rules)
    spec = load_spec(SPEC)
    s = batch.stock_spec(spec, "swing", "IDX:BBRI", 60, rules)
    assert s.long.rules == [*spec.long.rules, *rules] and spec.long.rules != s.long.rules  # a copy; the YAML spec is untouched
    assert batch.stock_spec(spec, "swing", "IDX:BBRI", 60).long.rules == spec.long.rules
    # a quiet stock, then +20%, +25%, +27% (the third big up day flags it), doubles next day, then dumps: the flag stays
    # on 20 sessions past the doubling and is off once the run is forgotten
    px = [100.0] * 40 + [120, 150, 190, 210, 160, 120] + [110.0] * 30
    idx = pd.date_range("2025-01-01", periods=len(px), freq="D", tz="UTC")
    c = pd.Series(px, index=idx)
    df = pd.DataFrame({"open": c, "high": c, "low": c, "close": c, "volume": 1e8})
    pump = Evaluator(df).eval(pumps.pump_expr(pumps.config("idx")))
    assert not pump.iloc[:42].any() and pump.iloc[42:63].all() and not pump.iloc[-1]


def test_reviewed_pumps_are_skipped_and_bad_filters_refused(tmp_path, monkeypatch):
    import json as _json

    from edgewise.backtest import pumps
    f = tmp_path / "review.json"
    f.write_text(_json.dumps({"reviewed": "2026-11-25", "stocks": [
        {"symbol": "IDX:MORA", "verdict": "manipulated", "reason": "UMA notice and suspension"},
        {"symbol": "IDX:BBRI", "verdict": "genuine", "reason": "earnings"}]}))
    monkeypatch.setattr(pumps, "REVIEW", f)
    skip = pumps.reviewed("idx")
    assert list(skip) == ["IDX:MORA"]
    row, pool = batch.run_one(load_spec(SPEC), "swing", "IDX:MORA", "", "2018-01-01", 0.3, "x", "clean", skip)
    assert row["error"].startswith("skipped: the pump reviewer") and pool["trades"] == []
    with pytest.raises(batch.BatchInputError):
        batch.start_job(load_spec(SPEC), "swing", [("IDX:AAA", "")], "custom", filter_="junk")


def test_pump_scan_ranks_the_most_flagged_stocks(tmp_path, monkeypatch):
    from edgewise.backtest import pumps
    monkeypatch.setattr(pumps, "CANDIDATES", tmp_path / "c.json")
    days = pd.date_range("2025-01-01", periods=80, freq="D")
    calm = [100.0] * 80
    pumped = [100.0] * 40 + [130, 170, 220, 260] + [150.0] * 36
    rows = [(d, t, p) for t, ps in (("CALM.JK", calm), ("PUMP.JK", pumped)) for d, p in zip(days, ps, strict=True)]
    panel = pd.DataFrame([{"date": d, "ticker": t, "open": p, "high": p, "low": p, "close": p, "volume": 1e6} for d, t, p in rows])
    out = pumps.scan(days=60, panel=panel.set_index(["date", "ticker"]))
    assert [r["symbol"] for r in out] == ["IDX:PUMP"] and out[0]["max_runup_pct"] >= 100 and (tmp_path / "c.json").exists()


def test_hold_rules_per_mode():
    """Swing: 6 months hard, 5 months soft; bagger: no cap (only the strategy's own time stop); intraday: 3 weeks
    hard, 1 week soft."""
    spec = load_spec(SPEC)  # its own time_stop_bars is 40
    free = dataclasses.replace(spec, exit={k: v for k, v in spec.exit.items() if k != "time_stop_bars"})
    assert batch.stock_spec(free, "bagger", "IDX:AAA", None).exit["time_stop_bars"] is None
    assert batch.stock_spec(spec, "bagger", "IDX:AAA", None).exit["time_stop_bars"] == 40
    assert batch.stock_spec(free, "bagger", "IDX:AAA", None).exit["soft_time_stop_bars"] is None
    s = batch.stock_spec(free, "swing", "IDX:AAA", 126, soft_bars=105)
    assert s.exit["time_stop_bars"] == 126 and s.exit["soft_time_stop_bars"] == 105
    s = batch.stock_spec(free, "intraday", "IDX:AAA", 15 * 7, soft_bars=5 * 7)
    assert s.exit["time_stop_bars"] == 105 and s.exit["soft_time_stop_bars"] == 35
    assert (batch.MODES["swing"]["cap_days"], batch.MODES["swing"]["soft_days"]) == (126, 105)
    assert batch.MODES["bagger"]["cap_days"] is None and batch.MODES["bagger"]["min_gain_pct"] == 100


RISK = {"account": {"risk_per_trade_pct": 1.0, "max_open_risk_pct": 5.0, "drawdown_halt_pct": 15.0},
        "position": {"max_position_pct": 20.0}, "buckets": {"idx_stocks": 60}}


def _demo_trade(sym, day0, day1, entry, stop, pct):
    t = lambda d: int(pd.Timestamp(f"2025-01-{d:02d}", tz="UTC").timestamp())
    return {"symbol": sym, "entry_time": t(day0), "exit_time": t(day1), "entry": entry, "stop": stop, "pct": pct}


def test_demo_account_sizes_by_risk_and_caps():
    """1% risk on a 10% stop = 10% of the balance; a 1% stop would be 100%, capped at the 20% max position."""
    d = batch.demo_account([_demo_trade("IDX:A", 2, 5, 1000.0, 900.0, 10.0),     # 10jt in, +10% = +1jt
                            _demo_trade("IDX:B", 6, 9, 1000.0, 990.0, -5.0)],    # 20.2jt in (20% of 101jt), -5%
                           100_000_000, 100, "idx", RISK)
    assert d["taken"] == 2 and d["skipped"] == 0 and d["currency"] == "IDR"
    assert d["end"] == 101_000_000 - 20_200_000 * 0.05
    assert [p["v"] for p in d["curve"]] == [100_000_000, 101_000_000, d["end"]] and d["halt_at"] is None


def test_demo_account_limits_overlap_lots_and_halt():
    # 6 trades open at once on a 1% stop: each wants 20%, the 60% bucket fits three, then nothing is left
    many = [_demo_trade(f"IDX:{c}", 2, 9, 1000.0, 990.0, -50.0) for c in "ABCDEF"]
    d = batch.demo_account(many, 100_000_000, 100, "idx", RISK)
    assert (d["taken"], d["skipped"]) == (3, 3)
    assert d["end"] == 100_000_000 - 3 * 20_000_000 * 0.5 and d["max_drawdown_pct"] == -30.0
    assert d["halt_at"] is not None  # -30% passed the 15% halt; shown, not applied
    assert [p["v"] for p in d["curve"]] == [100_000_000, d["end"]]  # three exits on one day: one chart point
    # less than one 100-share lot fits: skipped; a trade without its stop (old job): no demo at all
    assert batch.demo_account([_demo_trade("IDX:A", 2, 3, 2_000_000.0, 1_000_000.0, 5.0)], 100_000_000, 100, "idx", RISK)["taken"] == 0
    assert batch.demo_account([{**_demo_trade("IDX:A", 2, 3, 1000.0, 900.0, 5.0), "stop": None}], 1e8, 100, "idx", RISK) is None


def test_detached_job_survives_server_restart(sandbox, monkeypatch):
    """A job runs in its own session (a uvicorn --reload restart does not kill it) and reads its universe from the
    job file; the server keeps no in-memory copy."""
    calls = []
    monkeypatch.setattr(batch, "DETACH", True)
    class Proc:
        def wait(self): return 0
    monkeypatch.setattr(batch.subprocess, "Popen", lambda args, **kw: calls.append((args, kw)) or Proc())
    job_id = batch.start_job(load_spec(SPEC), "swing", [("IDX:AAA", "Aaa")], "custom")
    (args, kw), = calls
    assert kw["start_new_session"] is True and f"_worker({job_id!r})" in args[-1]
    assert job_id not in batch._JOBS
    job = batch.get_job(job_id)
    assert job["status"] == "running" and job["symbols"] == [["IDX:AAA", "Aaa"]]


def test_dead_worker_ends_the_job(sandbox):
    """A running job whose process is gone becomes an error with the place it stopped, instead of a frozen bar."""
    batch.BATCH_DIR.mkdir(parents=True)
    base = {"status": "running", "done": 44, "total": 838, "started": int(time.time())}
    batch._persist({"job_id": "aaaaaaaaaaaa", "pid": 2**22 + 12345, **base})        # no such process
    batch._persist({"job_id": "bbbbbbbbbbbb", "pid": os.getpid(), **base})          # alive
    batch._persist({"job_id": "cccccccccccc", **base})                              # worker not started yet
    batch._persist({"job_id": "dddddddddddd", **base, "started": 0})                # never started
    (batch.BATCH_DIR / "aaaaaaaaaaaa.log").write_text("Traceback ...\nMemoryError\n")
    dead = batch.get_job("aaaaaaaaaaaa")
    assert dead["status"] == "error" and "stopped at 44 of 838" in dead["error"] and "MemoryError" in dead["error"]
    assert json.loads((batch.BATCH_DIR / "aaaaaaaaaaaa.json").read_text())["status"] == "error"  # saved
    assert batch.get_job("bbbbbbbbbbbb")["status"] == "running"
    assert batch.get_job("cccccccccccc")["status"] == "running"
    assert batch.get_job("dddddddddddd")["status"] == "error"


def test_trade_records_carry_the_confluence_score_when_present():
    t = pd.DataFrame({"entry_time": [pd.Timestamp("2025-01-06", tz="UTC")], "exit_time": [pd.Timestamp("2025-01-08", tz="UTC")],
                      "entry": [100.0], "exit": [105.0], "stop": [97.0], "qty": [100], "pnl": [500.0], "r": [1.6],
                      "bars": [2], "reason": ["target"], "score": [3.0]})
    assert batch.trade_records(t, "IDX:X", 1e9)[0]["score"] == 3.0
    assert batch.trade_records(t.drop(columns="score"), "IDX:X", 1e9)[0]["score"] is None


def test_trade_records_keep_sub_cent_prices():
    import pandas as pd

    from edgewise.backtest import batch
    t = pd.DataFrame([{"entry_time": pd.Timestamp("2026-01-01", tz="UTC"), "exit_time": pd.Timestamp("2026-01-05", tz="UTC"),
                       "entry": 0.00001234, "exit": 0.00001500, "stop": 0.00001100, "qty": 1e9, "pnl": 2.5,
                       "r": 1.9, "bars": 4, "reason": "target"}])
    rec = batch.trade_records(t, "BINANCE:PEPEUSDT.P", None)[0]
    assert (rec["entry"], rec["exit"], rec["stop"]) == (0.00001234, 0.000015, 0.000011)
    assert batch._px(6300.0) == 6300.0 and batch._px(float("nan")) is None


def test_demo_account_does_not_depend_on_ticker_names():
    # round 14.5 audit: same-time entries were taken in symbol order, so a book read +190% where 50 orders gave +117%
    def book(names):  # four entries on one day, room for three (1% stops, 20% each, 60% bucket)
        return [_demo_trade(f"IDX:{n}", 2, 9, 1000.0, 990.0, pct) for n, pct in zip(names, (-30.0, -10.0, 10.0, 30.0))]
    a = batch.demo_account(book("ABCD"), 100_000_000, 100, "idx", RISK)
    z = batch.demo_account(book("DCBA"), 100_000_000, 100, "idx", RISK)
    assert {k: v for k, v in a.items()} == {k: v for k, v in z.items()}
    assert a["orders"] == batch.ORDERS and a["return_p5"] < a["return_pct"] < a["return_p95"]
    assert (a["taken"], a["skipped"]) == (3, 1)
