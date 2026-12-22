"""Known-answer cases against the untouched engine, metrics and grade code. python engine_cases.py [src_orig|src]"""
import sys, warnings
from pathlib import Path
warnings.filterwarnings("ignore")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "cache/repo" / (sys.argv[1] if len(sys.argv) > 1 else "src_orig")))
import numpy as np, pandas as pd
from edgewise.backtest import batch, engine, grade, metrics, montecarlo
from edgewise.strategies.spec import Side, StrategySpec

def bars(rows, tf="1D", start="2024-01-01"):
    i = pd.date_range(start, periods=len(rows), freq=tf, tz="UTC", name="time")
    return pd.DataFrame(rows, columns=["open", "high", "low", "close", "volume"], index=i, dtype=float)
def spec(rule="close == 101", exit=None, side="long", raw=None, risk=None):
    s = Side(rules=[rule])
    return StrategySpec("case", None, "crypto", ["SYNTH:X"], "1d", None, None, {}, s if side == "long" else None, s if side == "short" else None,
        {"stop": {"type": "percent", "value": 10}, "target": {"type": "rr", "value": 2}, **(exit or {})}, risk or {"initial_equity": 10000}, "market", raw=raw or {})
FREE = engine.Costs(0, 0, 0, 0)
def go(rows, s, costs=FREE, sym="SYNTH:X"):
    return engine.run(s, bars(rows), sym, costs=costs)
def show(name, got, want):
    ok = np.isclose(got, want, atol=1e-6) if isinstance(want, float) else got == want
    print(("OK   " if ok else "DIFF ") + name, "| got", got, "| want", want)

F = [100, 100, 100, 100, 1]
sig = [100, 101, 100, 101, 1]                     # close 101 fires; stop distance 10.1, 2R target 20.2
t = go([F]*20 + [sig, [102, 103, 101, 102, 1], [102, 200, 50, 102, 1], F], spec()).trades.iloc[0]
show("fill is the next open", t.entry, 102.0); show("stop first when both touch", t.reason, "stop"); show("stop is -1R", t.r, -1.0)
t = go([F]*20 + [sig, [102, 103, 101, 102, 1], [80, 81, 79, 80, 1], F], spec()).trades.iloc[0]
show("gap through the stop fills at the open", t.exit, 80.0)
t = go([F]*20 + [sig, [102, 103, 101, 102, 1], [150, 151, 149, 150, 1], F], spec()).trades.iloc[0]
show("gap over the target fills at the open", t.exit, 150.0)
t = go([F]*20 + [sig] + [[102, 103, 101, 102, 1]]*10, spec(exit={"time_stop_bars": 5})).trades.iloc[0]
show("time stop: 5 bars held, out at the 6th open", t.bars, 6)
# partials + break-even + trail in R: half off at 1R (112.1), rest stopped at break-even
ex = {"target": {"type": "none"}, "manage": {"partials": [{"at_r": 1, "pct": 50}], "breakeven_at_r": 1}}
t = go([F]*20 + [sig, [102, 113, 101.9, 112, 1], [112, 112, 90, 95, 1], F], spec(exit=ex)).trades.iloc[0]
show("half at +1R, half at break-even = +0.5R", round(t.r, 9), 0.5)
r = go([F]*20 + [sig, [102, 113, 101.9, 112, 1], [112, 112, 90, 95, 1], F], spec(exit=ex), engine.Costs(0.1, 0.2, 5, 0, 0.01))
show("account change = sum of trade pnl", round(r.equity.iloc[-1] - 10000, 6), round(float(r.trades.pnl.sum()), 6))
# costs double
c = engine.Costs(0.15, 0.25, 10, 100, 0.01, 1); k = c.scaled(2)
show("2x doubles fees, bps, funding, ticks; not the lot", (k.buy_fee_pct, k.sell_fee_pct, k.slippage_bps, k.funding_pct_8h, k.slippage_ticks, k.lot_size), (0.3, 0.5, 20, 0.02, 2, 100))
# signal on the bar before an exit at the open: is the re-entry taken?
rows = [F]*20 + [sig, [102, 103, 101, 102, 1], [102, 103, 101, 102, 1], [102, 103, 100, 101, 1], [102, 103, 101, 102, 1], F, F]
n = len(go(rows, spec(exit={"time_stop_bars": 3})).trades)
show("re-entry at the same open as a time stop (skipped by design)", n, 1)

# IDX: a session locked at the lower or upper limit (open = high = low = close)
rows = [[1000, 1000, 1000, 1000, 1]]*20 + [[1000, 1010, 1000, 1010, 1], [1010, 1015, 1005, 1010, 1], [860, 860, 860, 860, 1], [740, 740, 740, 740, 1], [700, 705, 690, 700, 1], [700]*4 + [1]]
s = spec("close == 1010"); s.market = "idx"
t = go(rows, s, sym="IDX:X").trades.iloc[0]
show("stop during a limit-down lock should wait for the first bar that trades (700)", t.exit, 700.0)
rows = [[1000, 1000, 1000, 1000, 1]]*20 + [[1000, 1010, 1000, 1010, 1], [1260, 1260, 1260, 1260, 1], [1400, 1410, 1390, 1400, 1], [1400]*4 + [1]]
t = go(rows, s, sym="IDX:X").trades
show("entry during a limit-up lock should not fill", 0 if t.empty else len(t), 0)

# metrics: bars per year for exchange-traded daily bars
i = pd.bdate_range("2020-01-01", "2023-12-29", tz="UTC"); eq = pd.Series(10000 * 1.1 ** (np.arange(len(i)) / (len(i) - 1) * 4), i)
show("CAGR of an account growing 10% a year on weekday bars", round(metrics.stats(pd.DataFrame(), eq, "1d", 10000)["cagr_pct"], 1), 10.0)

# grade: a batch whose out-of-sample trades all win
def tr(r, k, sym="IDX:A"): return {"symbol": sym, "r": r, "pct": 12.0 * r, "bars": 5, "exit_time": 1.7e9 + 86400 * k, "entry_time": 1.7e9 + 86400 * k - 400000, "entry": 1000, "stop": 900, "reason": "x", "value_traded": 1e10}
def det(rs, isr=None, x2=0.2):
    rows = [{"symbol": "IDX:A", "error": None}]
    return batch.detail(rows, {"IDX:A": {"trades": [tr(x, k) for k, x in enumerate(rs)], "is_r": isr or rs, "x2": (x2, len(rs))}}, "swing", "idx", 1.0, 100)[0]
g = det([1.0]*120)["gates"]["min_profit_factor"]; show("120 winners, no loser: profit-factor gate", g["pass"], True)
g = det([0.1496]*60 + [0.1496]*60)["gates"]["min_expectancy_r"]; show("expectancy 0.1496R against the 0.15R gate", g["pass"], False)
# the same edge and the same account, traded on 1 stock and on 8: does the drawdown gate depend on breadth?
rng = np.random.default_rng(1); base = rng.choice([2.0, -1.0], 60, p=[.45, .55])
def pooled(n):
    ts = [tr(x, k, f"IDX:S{j}") for k, x in enumerate(base) for j in range(n)]
    return batch.pooled_stats([x["r"] for x in ts])["max_drawdown_pct"]
print("INFO pooled 1%-a-trade drawdown, one 60-trade path copied to n stocks:", {n: pooled(n) for n in (1, 4, 8, 16)})
# verdict and grade against more data
def G(n, pf, dd, ex, ratio, x2):
    o = {"trades": n, "profit_factor": pf, "max_drawdown_pct": -dd, "expectancy_r": ex}
    gs = metrics.gates(o, {"expectancy_r": ex / ratio if ratio else -0.1}, {"expectancy_r": x2})
    v = metrics.verdict(gs); return grade.grade_result({"gates": gs, "verdict": v, "stats": {"oos": o, "x2": {"expectancy_r": x2}, "is": {"expectancy_r": 1}}, "tf": "1d"}, "swing")["grade"]
print("INFO weak rule, 3 gates failed: 99 trades", G(99, 1.1, 30, .1, 1, .01), "| 100 trades", G(100, 1.1, 30, .1, 1, .01), "(more data, lower grade)")
print("INFO in-sample +0.01R:", G(150, 1.6, 10, .3, 30, .2), "| in-sample -0.01R:", G(150, 1.6, 10, .3, 0, .2), "| in-sample +0.70R:", G(150, 1.6, 10, .3, .43, .2))
