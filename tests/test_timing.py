from edgewise.backtest import engine
from edgewise.backtest.timing import days_to_target, level_for


def test_level_rounds_up_and_caps():
    assert level_for(1.0) == 1 and level_for(2.4) == 3 and level_for(7) == 8 and level_for(11) is None


def test_days_from_trades():
    trades = [{"to_r": {"1": 2, "2": 5}} for _ in range(10)] + [{"to_r": {"1": 4}} for _ in range(10)]
    d = days_to_target(trades, 2)
    assert d["hit_pct"] == 50.0 and d["median_days"] == 5 and d["n"] == 20
    assert days_to_target(trades, 1)["median_days"] == 3
    h = days_to_target(trades, 2, tf="1h")
    assert h["median_days"] == round(5 / 7, 1)
    assert days_to_target(trades[:5], 1) is None  # too few trades to say


def test_engine_records_bars_to_r():
    import numpy as np
    import pandas as pd

    from edgewise.strategies.spec import Side, StrategySpec
    idx = pd.date_range("2024-01-01", periods=12, freq="1h", tz="UTC")
    df = pd.DataFrame({"open": 100.0, "high": 101.0, "low": 99.0, "close": 100.0, "volume": 1.0}, index=idx)
    df.loc[idx[5], "close"] = 101
    df.loc[idx[6], ["open", "high", "low", "close"]] = [102, 103, 101, 102]
    df.loc[idx[7], ["open", "high", "low", "close"]] = [102, 109, 101.5, 108]  # +1R (stop 5% of 101 below entry)
    spec = StrategySpec(name="t", path=None, market="crypto", symbols=["SYNTH:t"], timeframe="1h", start=None, end=None,
                        indicators={}, long=Side(rules=["close > 100.5"]), short=None,
                        exit={"stop": {"type": "percent", "value": 5}, "target": {"type": "none"}},
                        risk={"initial_equity": 10_000, "risk_per_trade_pct": 1}, costs={"fee_pct": 0, "slippage_bps": 0})
    t = engine.run(spec, df, "SYNTH:t").trades.iloc[0]
    assert t["bars_1r"] == 2 and np.isnan(t["bars_2r"])


def test_backed_level_uses_the_strategys_own_misses_and_needs_enough_hits():
    from edgewise.backtest.timing import backed_level

    def trades(n2, n_miss, loss):  # n2 trades reach 2R (and 1R), the rest reach nothing and lose `loss`
        return [{"r": 2.5, "to_r": {"1": 1, "2": 4}}] * n2 + [{"r": -loss, "to_r": {}}] * n_miss
    b = backed_level(trades(28, 72, 0.6))
    two = b["levels"][1]
    assert b["level_r"] == 2 and b["n"] == 100 and two["hit_pct"] == 28.0 and two["need_pct"] == 23.1 and two["ok"]
    assert backed_level(trades(28, 72, 1.0))["level_r"] == 0     # full 1R losses need 33.3% at 2R and 50% at 1R
    assert backed_level(trades(9, 30, 0.01))["level_r"] == 0     # clears break-even, but on 9 hits only
    assert backed_level(trades(10, 30, 0.01))["level_r"] == 2
    assert backed_level(trades(10, 9, 0.5)) is None and backed_level([]) is None
    assert backed_level([{"r": None, "to_r": {"1": 1}}] * 30) is None  # a trade without its R cannot be counted
