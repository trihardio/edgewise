"""The newest brief shows the Screener's scan as its picks, each with a chart and a computed analysis (D-113)."""
import json

import numpy as np
import pandas as pd
import yaml
from test_brief import DAYS, N, _ctx, _graded

from lemma.brief import analysis, build
from lemma.screener import scan
from lemma.strategies.spec import load_spec


def _row(ctx, ticker, spec, day, fired=False, tf="1d", **over):
    close = float(ctx.raw_close(len(ctx.dates) - 1)[ticker])
    rules = load_spec(spec).long.rules
    missing = [] if fired else [rules[0]]
    return {"symbol": f"IDX:{ticker}", "name": ticker, "side": "long", "strategy": "Test Uptrend", "spec": str(spec),
            "strategy_grade": "C", "tf": tf, "fired": fired, "share": 1.0 if fired else 0.8, "met": 5 if fired else 4,
            "total": 5, "missing": missing, "flags": {"trend": True, "level": False}, "pump": None, "eta": None,
            "bar_time": int(pd.Timestamp(day).timestamp()), "grade": "B", "score": 70, "risk": "high", "rr": 2.0,
            "why": ["first reason", "second reason"],
            "plan": {"entry": close, "stop": close * 0.9, "targets": [close * 1.2], "target_note": None,
                     "value_traded": 5e9, "atr_pct": 2.0}} | over


def _live(tmp_path, monkeypatch, rows_of):
    ctx = _ctx(tmp_path, monkeypatch, N)
    _graded(tmp_path, monkeypatch)
    spec = tmp_path / "test-uptrend.yaml"
    seen = []

    def fake(market, kind, venue="binance", progress=None, now=None):
        seen.append((market, kind, now))
        return {"rows": rows_of(ctx, spec) if kind == "swing" else [], "errors": []}
    monkeypatch.setattr(scan, "scan", fake)
    monkeypatch.setattr(build, "headlines", lambda cfg: [])
    monkeypatch.setattr(build, "_story", lambda ctx, i: None)
    monkeypatch.setattr(build, "BRIEFS", tmp_path / "briefs")
    return ctx, build.build(ctx, live=True), seen


def test_the_newest_brief_shows_every_stock_the_screener_lists_with_chart_and_analysis(tmp_path, monkeypatch):
    def rows(ctx, spec):
        a, b, c = list(ctx.p["close"].columns[:3])
        return [_row(ctx, b, spec, DAYS[-1], stock_rank={"grade": "A", "up20_pct": 53}), _row(ctx, a, spec, DAYS[-1], fired=True),
                _row(ctx, b, spec, DAYS[-1], grade="D"),  # the same stock again: its best row is kept
                _row(ctx, c, spec, DAYS[-9])]  # no bar this session
    ctx, b, seen = _live(tmp_path, monkeypatch, rows)
    first, second = ctx.p["close"].columns[1], ctx.p["close"].columns[0]
    got = b["picks"]["swing"]
    assert [p["ticker"] for p in got] == [first, second]  # the Screener's order
    assert [p["stock_rank"] for p in got] == [{"grade": "A", "up20_pct": 53}, None]
    assert [(p["fired"], p["trade_grade"], p["risk"]) for p in got] == [(False, "B", "high"), (True, "B", "high")]
    assert got[0]["trade_why"] == "first reason. second reason" and "setting up" in got[0]["thesis"]
    assert b["pick_rules"]["source"] == "screener" and "1 with the entry on, 1 still setting up" in b["pick_rules"]["note"]
    assert "1 scan row had no bar that session" in b["pick_rules"]["note"]
    assert b["status"]["validated"] is False
    cards = {s["ticker"]: s for s in b["stocks"]}
    for p in got:
        assert p["analysis"]["verdict"] and p["analysis"]["do"] and "scan" not in p
        assert any(d["tool"] == "LineToolRiskRewardLong" for d in cards[p["ticker"]]["drawings"])
    assert got[0]["analysis"]["verdict"].startswith("Not a buy yet") and got[0]["analysis"]["needs"]
    assert got[1]["analysis"]["verdict"].startswith("Entry on") and not got[1]["analysis"]["needs"]
    end = (DAYS[-1] + pd.Timedelta(days=1)).tz_localize("Asia/Jakarta").timestamp()
    assert [s[:2] for s in seen] == [("idx", "intraday"), ("idx", "swing")] and all(s[2] <= end for s in seen)


def test_a_past_day_is_replayed_without_the_screener(tmp_path, monkeypatch):
    ctx, _, seen = _live(tmp_path, monkeypatch, lambda ctx, spec: [])
    seen.clear()
    b = build.build(ctx, DAYS[-20], live=True)
    assert b["pick_rules"]["source"] == "strategies" and seen == []


def test_a_setup_that_had_not_triggered_is_not_a_forward_test_trade(tmp_path, monkeypatch):
    ctx, b, _ = _live(tmp_path, monkeypatch, lambda ctx, spec: [
        _row(ctx, ctx.p["close"].columns[0], spec, DAYS[-1]),
        _row(ctx, ctx.p["close"].columns[1], spec, DAYS[-1], fired=True)])
    (tmp_path / "briefs").mkdir(exist_ok=True)
    (tmp_path / "briefs" / f"{b['date']}.json").write_text(json.dumps(b))
    assert build.live_record(ctx)["picks"] == 1


def test_an_hourly_scan_for_a_past_session_sees_no_later_bar(monkeypatch):
    from lemma.data import market
    idx = pd.date_range("2026-11-26 02:00", periods=80, freq="h", tz="UTC")
    df = pd.DataFrame({k: 1.0 for k in ("open", "high", "low", "close", "volume")}, index=idx)
    monkeypatch.setattr(market, "load_ohlcv", lambda *a, **k: df.copy())
    now = pd.Timestamp("2026-11-27 17:00", tz="UTC")
    bars, errors = {}, []
    scan._stock_hourly([{"symbol": "IDX:AAAA"}], ["1h"], now.timestamp(), bars, errors)
    assert not errors and bars[("IDX:AAAA", "1h")].index[-1] == now - pd.Timedelta(hours=1)


def test_an_hourly_chart_is_in_jakarta_time_with_the_plan_after_the_last_bar():
    idx = pd.date_range("2026-10-01 02:00", periods=300, freq="h", tz="UTC")
    c = 1000 + 50 * np.sin(np.arange(300) / 9) + np.arange(300) / 5
    df = pd.DataFrame({"open": c, "high": c + 8, "low": c - 8, "close": c, "volume": 1e6}, index=idx)
    bands = yaml.safe_load(
        (build.ROOT / "config" / "markets.yaml").read_text(encoding="utf-8"))["idx"]["tick_size_bands"]
    ch = build._hourly_chart(df, {"entry": 1000.0, "stop_dist": 30.0, "target_dist": 60.0}, "intraday", bands)
    last = ch["candles"][-1]["t"]
    assert last == int(idx[-1].timestamp()) + 7 * 3600  # the axis prints the stamp as it is, so it reads WIB
    box = next(d for d in ch["drawings"] if d["tool"] == "LineToolRiskRewardLong")
    assert box["points"][0]["t"] == last + 3 * 3600 and len(ch["ma20_line"]) == 300
    assert not any("-session" in x["why"] for x in ch["supports"] + ch["resistances"])


def test_a_missing_rule_is_shown_with_its_numbers():
    spec = load_spec(build.ROOT / "strategies" / "idx-52w-high-hold-v8.yaml")
    c = np.r_[np.linspace(900, 1200, 300), np.full(20, 1100.0)]
    df = pd.DataFrame({"open": c, "high": c, "low": c, "close": c, "volume": 1e6},
                      index=pd.bdate_range("2025-01-01", periods=320, tz="UTC"))
    ev = analysis.evaluator(spec, df)
    assert analysis.gap(ev, spec, "close > year_high") == "close > year_high: now 1,100, needs above 1,200 (+9.1% from the close)"
    assert analysis.gap(ev, spec, "close / close < 0.9999") == "close / close < 0.9999: now 1.0000, needs below 0.9999"
    assert analysis.gap(ev, spec, "crosses_above(close, year_high)") == "crosses_above(close, year_high)"
