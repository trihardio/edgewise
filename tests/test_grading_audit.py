"""Round 18 grading audit: one test per patch. Every test here fails on the code before patches.diff."""
import numpy as np
import pandas as pd
import pytest

from lemma.backtest import batch, engine, grade, metrics, service
from lemma.strategies.spec import Side, StrategySpec

FREE = engine.Costs(0, 0, 0, 0)
FLAT = [1000, 1000, 1000, 1000, 1]
SIGNAL = [1000, 1010, 1000, 1010, 1]  # the close of 1010 fires; a 10% stop sits 101 under the entry


def _bars(rows, start="2024-01-01"):
    i = pd.date_range(start, periods=len(rows), freq="1D", tz="UTC", name="time")
    return pd.DataFrame(rows, columns=["open", "high", "low", "close", "volume"], index=i, dtype=float)


def _spec(raw=None, **exit_):
    return StrategySpec("case", None, "idx", ["IDX:X"], "1d", None, None, {}, Side(rules=["close == 1010"]), None,
                        {"stop": {"type": "percent", "value": 10}, "target": {"type": "none"}, **exit_},
                        {"initial_equity": 1e8}, "market", raw=raw or {})


def _run(rows, spec, symbol="IDX:X"):
    return engine.run(spec, _bars([FLAT] * 20 + [SIGNAL] + rows), symbol, costs=FREE).trades


def test_no_buy_fills_on_a_limit_up_lock():
    rows = [[1110] * 4 + [1], [1200, 1210, 1190, 1200, 1], FLAT]
    assert _run(rows, _spec()).empty
    assert len(_run(rows, _spec(), "SYNTH:X")) == 1  # only IDX has the limit


def test_a_buy_stop_stays_live_through_a_limit_up_lock():
    rows = [[1110] * 4 + [1], [1200, 1210, 1190, 1200, 1], FLAT]
    t = _run(rows, _spec({"entry": {"stop": {"within_bars": 2}}}))
    assert t.iloc[0]["entry"] == 1200  # the first session that traded, not the locked one


def test_an_exit_due_on_a_limit_down_lock_waits_for_the_first_open_that_trades():
    held = [1010, 1015, 1005, 1010, 1]
    t = _run([held, [860] * 4 + [1], [740] * 4 + [1], [700, 705, 690, 700, 1], FLAT], _spec()).iloc[0]
    assert t["exit"] == 700 and t["reason"] == "stop_gap"
    t = _run([held, held, [860] * 4 + [1], [700, 705, 690, 700, 1], FLAT], _spec(time_stop_bars=2)).iloc[0]
    assert t["exit"] == 700 and t["reason"] == "time_stop"


def test_yearly_figures_use_the_bars_a_stock_really_has():
    i = pd.bdate_range("2020-01-01", "2023-12-29", tz="UTC")
    eq = pd.Series(1e4 * 1.1 ** (np.arange(len(i)) / (len(i) - 1) * 4), i)
    assert metrics.stats(pd.DataFrame(), eq, "1d", 1e4)["cagr_pct"] == pytest.approx(10, abs=0.1)


def test_the_2x_cost_gate_reads_out_of_sample_trades(monkeypatch):
    def fake(spec, df, symbol, costs=None):
        r = [0.5] * 5 + ([0.5] * 5 if costs is None else [-0.1] * 5)  # at 2x costs only the out-of-sample half loses
        t = pd.DataFrame({"entry_time": df.index[[*range(5), *range(90, 95)]], "exit_time": df.index[[*range(1, 6), *range(91, 96)]],
                          "r": r, "pnl": r, "bars": 1, "reason": "x"})
        return engine.Result(spec, symbol, t, pd.Series(1e4, df.index), df, FREE)
    monkeypatch.setattr(service.engine, "run", fake)
    out = service.run_backtest(_spec(), "IDX:X", _bars([FLAT] * 100), 0.3, write_report=False)
    assert out["stats"]["x2"]["expectancy_r"] > 0  # the whole run hides it
    assert not out["gates"]["must_survive_2x_costs"]["pass"]


def test_every_stock_of_a_batch_shares_one_out_of_sample_date():
    assert metrics.common_cut("2020-01-01", "2030-01-01", 0.3) == "2027-01-01"


def _detail(rs):
    ts = [{"symbol": "IDX:A", "r": r, "pct": r, "bars": 5, "exit_time": 1.7e9 + 86400 * k, "entry_time": 1.69e9 + 86400 * k, "entry": 1000,
           "stop": 900, "reason": "x", "value_traded": 1e10} for k, r in enumerate(rs)]
    return batch.detail([{"symbol": "IDX:A", "error": None}], {"IDX:A": {"trades": ts, "is_r": rs, "x2": (0.2, len(rs))}}, "swing", "idx", 1.0, 100)[0]


def test_batch_gates_use_unrounded_figures_and_accept_a_list_without_losers():
    assert not _detail([0.1496] * 120)["gates"]["min_expectancy_r"]["pass"]
    assert _detail([1.0] * 120)["gates"]["min_profit_factor"]["pass"]


def test_a_batch_carried_by_a_few_months_is_capped_at_c():
    full = {"batch": True, "mode": "swing", "stock_r": {f"S{k}": [1.0, 1.0, -0.5] for k in range(60)}, "summary": {"pooled_avg_win_pct": 20}}
    assert grade.robustness(full, "swing")["cap"] == "A"
    months = {"2024-01": [2.0] * 40, **{f"2024-{m:02d}": [-0.2] * 14 for m in range(2, 12)}}
    assert grade.robustness({**full, "month_r": months}, "swing")["cap"] == "C"


def test_a_saved_batch_says_when_its_costs_or_rules_moved():
    from dataclasses import asdict

    from lemma.strategies.spec import load_spec
    path = "strategies/idx-52w-high-hold-v10.yaml"
    spec = load_spec(grade.ROOT / path)
    j = {"spec": path, "mode": "swing", "rows": [{"symbol": "IDX:BBRI"}], "rules": grade.rules_key(spec),
         "costs": asdict(engine.Costs.from_spec(batch.stock_spec(spec, "swing", "IDX:BBRI", None)))}
    assert grade._stale(j) is None
    assert "slippage_ticks" in grade._stale({**j, "costs": {**j["costs"], "slippage_ticks": 0}})
    assert "rules changed" in grade._stale({**j, "rules": "x"})


def test_a_batch_run_with_other_holding_limits_is_out_of_date():
    """Hourly stock tests sell by the 15 and 5 day limits (D-064). A strategy's own shorter stop makes them irrelevant."""
    def said(spec, own, **limits):
        return grade._stale({"mode": "intraday", "costs": {}, "spec": f"strategies/{spec}.yaml", **limits,
                             "rows": [{"symbol": "IDX:BBRI", "time_stop_bars": own}]}) or ""
    assert "holding limits" in said("idx-intraday-opening-range-break-v3", None, cap_days=None, soft_days=None)
    assert "holding limits" not in said("idx-intraday-opening-range-break-v3", 105, cap_days=15, soft_days=5)
    assert "holding limits" not in said("crypto-delisting-notice-short", 72, cap_days=None, soft_days=None)
