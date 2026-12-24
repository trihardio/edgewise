"""The Screener hunt: closed bars only, stacked-confirmation gate, plans, risk checks, journal, final-call refusal.
Offline: scans are replaced by synthetic bars and every file goes to tmp_path."""
import json
from datetime import UTC, datetime

import pandas as pd
import pytest

from lemma.data.market import load_ohlcv
from lemma.screener import hunt, learn

CFG = hunt.config()
LIMITS = hunt._limits()


def _df(n: int, freq: str, end: str) -> pd.DataFrame:
    idx = pd.date_range(end=end, periods=n, freq=freq, tz="UTC")
    return pd.DataFrame({"open": 1.0, "high": 1.1, "low": 0.9, "close": 1.0, "volume": 10.0}, index=idx)


def test_closed_only_drops_the_forming_bar():
    now = datetime(2026, 11, 24, 10, 0, tzinfo=UTC).timestamp()
    crypto = _df(5, "4h", "2026-11-24 08:00")  # the 08:00 bar closes at 12:00
    assert len(hunt.closed_only(crypto, "4h", "crypto", now)) == 4
    assert len(hunt.closed_only(crypto, "4h", "crypto", now + 3 * 3600)) == 5
    idx = _df(5, "1D", "2026-11-24").tz_localize(None)
    before = datetime(2026, 11, 24, 8, 0, tzinfo=UTC).timestamp()  # 15:00 Jakarta: session still open
    after = datetime(2026, 11, 24, 9, 30, tzinfo=UTC).timestamp()   # 16:30 Jakarta
    assert len(hunt.closed_only(idx, "1d", "idx", before)) == 4
    assert len(hunt.closed_only(idx, "1d", "idx", after)) == 5


def test_one_weak_signal_never_clears_the_gate():
    w = hunt.weights(CFG)
    weak = {k: False for k in hunt.CONFIRMATIONS} | {"strategy": True, "volume": True}
    why = hunt.gate(weak, hunt.score_of(weak, w), CFG, LIMITS)
    assert any("trend" in x for x in why) and any("structure" in x for x in why)
    assert any("must stack" in x for x in why) and any("confluence" in x for x in why)
    three = {k: False for k in hunt.CONFIRMATIONS} | {"trend": True, "structure": True, "volume": True}
    assert any("must stack" in x for x in hunt.gate(three, hunt.score_of(three, w), CFG, LIMITS))
    allin = {k: True for k in hunt.CONFIRMATIONS}
    assert hunt.score_of(allin, w) == 10 and hunt.gate(allin, 10, CFG, LIMITS) == []


def test_plan_uses_the_last_swing_and_the_next_opposing_swing():
    facts = {"close": 1000.0, "atr": 20.0, "swing_lows": [940.0, 960.0], "swing_highs": [1100.0, 1080.0]}
    c = {"symbol": "IDX:TEST", "tf": "1d"}
    p = hunt.build_plan(c, "long", facts, None, CFG, hunt.idx_tick(1000))
    assert p["stop"] == 955 and p["targets"][0] == 1080  # 960 - 0.25 ATR, rounded down to the 5-rupiah tick
    assert p["rr"] == round(80 / 45, 2) and "swing" in p["stop_from"] and p["max_bars"] == CFG["max_bars"]["1d"]
    short = hunt.build_plan({"symbol": "BINANCE:XUSDT", "tf": "4h"}, "short",
                            {"close": 100.0, "atr": 2.0, "swing_lows": [90.0], "swing_highs": [104.0]}, None, CFG, 0.0)
    assert short["stop"] == 104.5 and short["targets"][0] == 90.0
    far = hunt.build_plan(c, "long", facts | {"swing_lows": [900.0]}, None, CFG, hunt.idx_tick(1000))
    assert far["stop"] == 970 and "1.5 ATR" in far["stop_from"]  # a swing 5 ATR away is not a stop anyone holds
    sig = {"stop_dist": 30.0, "target_dist": 120.0}
    p2 = hunt.build_plan(c, "long", facts, sig, CFG, hunt.idx_tick(1000))
    assert p2["stop"] == 970 and p2["targets"][0] == 1120 and "strategy" in p2["stop_from"]


def test_risk_idx_is_long_only_without_leverage():
    c = {"symbol": "IDX:BBRI", "market": "idx"}
    book = {"open": [], "drawdown_pct": {}, "lost_today_pct": {}}
    short = hunt.risk_check(c, "short", {"entry": 4000, "stop": 4100, "targets": [3700]}, 1e8, book, [], LIMITS)
    failed = {x["id"] for x in short["checks"] if not x["pass"]}
    assert {"idx_long_only", "short_allowed"} <= failed and not short["ok"]
    full = [{"symbol": f"IDX:X{i}", "market": "idx", "plan": {"position_value": 3e7, "loss_at_stop": 1e5}} for i in range(3)]
    long = hunt.risk_check(c, "long", {"entry": 4000, "stop": 3900, "targets": [4300]}, 1e8,
                           {"open": full, "drawdown_pct": {}, "lost_today_pct": {}}, [], LIMITS)
    failed = {x["id"] for x in long["checks"] if not x["pass"]}
    assert "no_leverage" in failed and "cluster" in failed  # 90 M open + 20 M new > 100 M equity; a 4th IDX position
    halted = hunt.risk_check(c, "long", {"entry": 4000, "stop": 3900, "targets": [4300]}, 1e8,
                             {"open": [], "drawdown_pct": {"idx": 20.0}, "lost_today_pct": {}}, [], LIMITS)
    assert "drawdown_halt" in {x["id"] for x in halted["checks"] if not x["pass"]}


def test_run_journals_once_per_setup_and_refuses_untested_takes(tmp_path, monkeypatch):
    jr = tmp_path / "journal.jsonl"
    real_load, real_save, real_append = learn.load_journal, learn.save_journal, learn.append
    monkeypatch.setattr(learn, "load_journal", lambda *a, **k: real_load(jr))
    monkeypatch.setattr(learn, "save_journal", lambda entries, *a, **k: real_save(entries, jr))
    monkeypatch.setattr(learn, "append", lambda entries, *a, **k: real_append(entries, jr))
    monkeypatch.setattr(hunt, "RUNS", tmp_path / "runs")
    # signals on trial read FRED through trial.context: keep this test offline
    monkeypatch.setattr(hunt.trial, "context", lambda m, tf, bench=None: {"market": m, "tf": tf, "bench_close": bench})
    from lemma.backtest import grade as gr
    monkeypatch.setattr(gr, "strategy_grades", lambda results=None: [])
    bars = load_ohlcv("SYNTH:demo", "1d").iloc[-400:]
    bars.index = bars.index.tz_localize(None) if bars.index.tz is not None else bars.index

    def fake_scan(cfg, now):
        rows = [{"symbol": f"IDX:S{i}", "name": f"S{i}", "market": "idx", "tf": "1d", "bars": bars.iloc[: len(bars) - i * 5],
                 "liquidity": 1e10 - i, "liquid": True} for i in range(4)]
        return rows, {"universe": 4, "liquid": 4, "shortlisted": 4}

    monkeypatch.setattr(hunt, "scan_idx", fake_scan)
    tags = []  # the bars a strategy is handed name their stock: foreign_net() looks it up by that tag
    real_signal = hunt.strategy_signal
    monkeypatch.setattr(hunt, "strategy_signal", lambda spec, df, side, look: (
        tags.append(df.attrs.get("symbol")), real_signal(spec, df, side, look))[1])
    out = hunt.run(("idx",), now=datetime(2027, 1, 1, tzinfo=UTC).timestamp())
    assert all(t in {f"IDX:S{i}" for i in range(4)} for t in tags)
    assert out["paper_only"] and len(out["candidates"]) == 4
    assert all(c["side"] == "long" for c in out["candidates"])  # IDX hunts longs only
    assert out["summary"]["take"] == 0  # no strategy is graded: nothing can be taken
    lines = [json.loads(x) for x in jr.read_text().splitlines()]
    assert len(lines) == 4 and all(e["final"] is None and e["outcome"] is None for e in lines)
    # every decision records the signals on trial, which never enter the score
    assert all("rsi_extreme" in e["trial"] and "rsi_extreme" not in e["confirmations"] for e in lines)
    saved = json.loads((tmp_path / "runs" / f"{out['run_id']}.json").read_text())
    assert saved["run_id"] == out["run_id"]

    again = hunt.run(("idx",), now=datetime(2027, 1, 1, 1, tzinfo=UTC).timestamp())
    assert len(jr.read_text().splitlines()) == 4  # same closed bars: no second journal line per setup

    sym = out["candidates"][0]["symbol"]
    with pytest.raises(ValueError, match="Refused"):
        hunt.decide(again["run_id"], sym, "take", "looks good")
    done = hunt.decide(again["run_id"], sym, "skip", "no graded strategy behind it")
    assert done["final"]["call"] == "skip"
    entry = next(e for e in map(json.loads, jr.read_text().splitlines()) if e["symbol"] == sym)
    assert entry["final"]["call"] == "skip" and entry["stage"] == "final"
    with pytest.raises(ValueError):
        hunt.decide(out["run_id"], sym, "maybe", "x")


def test_live_scans_list_a_daily_idx_buy_stop_strategy_and_skip_every_other_entry_order(tmp_path, monkeypatch):
    """entry.stop on IDX daily bars can be placed on paper (D-165); the hunt's own plan still enters at the close."""
    (tmp_path / "strategies").mkdir()
    for name, tf, entry in (("Plain", "1d", ""), ("Stop", "1d", "entry:\n  stop: {within_bars: 2}\n"),
                            ("Hourly stop", "1h", "entry:\n  stop: {within_bars: 2}\n"),
                            ("Limit", "1d", "entry:\n  limit: {atr_back: 0.5, within_bars: 3}\n")):
        (tmp_path / "strategies" / f"{name}.yaml").write_text(f"name: {name}\nmarket: idx\ntimeframe: {tf}\nstatus: backtesting\n{entry}")
    monkeypatch.setattr(hunt, "ROOT", tmp_path)
    assert [s["name"] for s in hunt.strategies_for("idx", [])] == ["Plain", "Stop"]
    assert [s["name"] for s in hunt.strategies_for("idx", [], stop_entries=False)] == ["Plain"]


def test_a_take_that_was_never_bought_moves_no_money():
    took = {"final": {"call": "take"}, "market": "idx", "t": 1.0, "plan": {"loss_at_stop": 100.0}}
    lost, missed = took | {"outcome": {"r": -1.0, "resolved_t": 2.0}}, took | {"outcome": {"result": "not bought", "r": None, "resolved_t": 3.0}}
    both, one = (hunt.open_book(x, {"idx": 10_000.0}, 4.0) for x in ([lost, missed], [lost]))
    assert both == one
