"""Self-test for the positioning family code (hand-computed numbers). Run: .venv/bin/python -I <this file>."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402

xs = lib.xs


def synth(O, C, H, F=None):
    O, C, H = (np.array(a, float) for a in (O, C, H))
    N, M = O.shape
    D = xs.Data(arrays={"days": pd.date_range("2023-01-02", periods=N, freq="D", tz="UTC"), "syms": [f"C{j}USDT" for j in range(M)],
                        "O": O, "C": C, "QV": np.ones((N, M)), "F": np.zeros((N, M)) if F is None else np.array(F, float),
                        "cost": np.full(M, 0.0015), "FS": np.zeros((N, M)), "FK": np.zeros((N, M))})
    D.H = H
    return D


# 1. long trade: entry 100, ATR 2 -> stop 96, target 104 (2R). Bar 2 opens at 95 (gap below the stop) -> fill 95.
idx = pd.date_range("2023-03-01", periods=5, freq="h", tz="UTC")
b = pd.DataFrame({"open": [100, 99, 95, 97, 98], "high": [101, 100, 96, 99, 99], "low": [98.5, 97, 94, 96, 97],
                  "close": [99, 98, 95.5, 98, 98], "quote_volume": 1.0}, index=idx)
fund = pd.Series([0.0001, 0.0002], index=[idx[0], idx[1] + pd.Timedelta("30min")])  # first at entry time: excluded
r = lib.long_trade(b, fund, "XUSDT", idx[0], atr=2.0)
side = 0.0005 + 0.0010
exp = 95 / 100 - 1 - side - side * 0.95 - 0.0002
assert r["why"] == "stop" and r["exit"] == 95 and abs(r["ret"] - exp) < 1e-12, r
assert abs(r["R"] - exp / 0.04) < 1e-12
r2 = lib.long_trade(b, fund, "XUSDT", idx[0], atr=2.0, k=2.0)
assert abs(r2["ret"] - (95 / 100 - 1 - 2 * side - 2 * side * 0.95 - 0.0004)) < 1e-12
# target hit inside bar 1 when the stop is far: ATR 0.5 -> stop 99, target 102; bar 0 low 98.5 hits the stop first
r3 = lib.long_trade(b, None, "BTCUSDT", idx[0], atr=0.5)
assert r3["why"] == "stop" and r3["exit"] == 99.0
# no stop, no target within 3 h -> time exit at the close of the bar before entry + 3 h, missing funding charged
r4 = lib.long_trade(b, None, "BTCUSDT", idx[0], atr=10.0, hold_h=3)
assert r4["why"] == "time" and r4["exit"] == 95.5 and r4["funding"] == 0.0           # 3 h < 8 h: nothing charged

# 2. simulator without a liquidation = round 10 xs.simulate
O = [[10, 20], [11, 19], [12, 18], [12, 18]]
C = [[11, 19], [12, 18], [12, 18], [13, 17]]
H = [[11, 20], [12, 20], [12, 18], [13, 18]]
D = synth(O, C, H)
reb = np.array([0, 2])
W = np.array([[0.5, -0.5], [0.5, -0.5]])
a, bb = lib.simulate(D, reb, W, liq=True), xs.simulate(D, reb, W)
assert np.allclose(a["eq"], bb["eq"]) and np.allclose(a["wr"], bb["wr"]) and a["liquidations"] == 0

# 3. liquidation: short leg filled at 20, day-1 high 41 >= 40 -> closed at 40 (loss = 100% of the 0.5 leg) + exit cost
H2 = [[11, 20], [12, 41], [12, 18], [13, 18]]
O2 = [[10, 20], [11, 30], [12, 18], [12, 18]]
C2 = [[11, 25], [12, 35], [12, 18], [13, 17]]
D2 = synth(O2, C2, H2)
run = lib.simulate(D2, np.array([0]), np.array([[0.5, -0.5]]))
E = 1.0 - 1.0 * 0.0015                                 # entry cost on gross 1
q0, q1 = 0.5 * 1.0 / 10, -0.5 * 1.0 / 20
E += q0 * (11 - 10) + q1 * (25 - 20)                   # day 0
E += q0 * (12 - 11) + q1 * (40 - 25)                   # day 1: long marks, short closed at 40
E -= abs(q1 * 40) * 0.0015
assert run["liquidations"] == 1 and abs(run["eq"][1] - E) < 1e-12, (run["eq"][1], E)
assert abs(run["eq"][3] - (E + q0 * (13 - 12))) < 1e-12  # short stays flat after its liquidation
# gap above the liquidation price fills at the open
O3 = [[10, 20], [11, 45], [12, 18], [12, 18]]
H3 = [[11, 20], [12, 46], [12, 18], [13, 18]]
run3 = lib.simulate(synth(O3, C2, H3), np.array([0]), np.array([[0.5, -0.5]]))
E3 = 1.0 - 0.0015 + q0 * 1 + q1 * 5 + q0 * 1 + q1 * (45 - 25) - abs(q1 * 45) * 0.0015
assert abs(run3["eq"][1] - E3) < 1e-12

# 4. 7-day mean reads rows t-7..t-1 only; leak=1 reads t-6..t
X = np.arange(20, dtype=float)[:, None] * np.ones((1, 2))
assert lib.mean7(X, 10)[0] == np.mean(np.arange(3, 10)) and lib.mean7(X, 10, leak=1)[0] == np.mean(np.arange(4, 11))
X[5:9, 1] = np.nan
assert np.isnan(lib.mean7(X, 10)[1])                   # 3 valid of 7 < 5
print("self-test ok")
