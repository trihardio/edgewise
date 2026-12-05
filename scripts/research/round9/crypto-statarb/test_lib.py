"""Self-check of lib.trade_pnl on a hand-computed two-leg trade (fills, fees, slippage, funding sign, 2x rule,
daily mark-to-market adding up, stale exit at a delisting).

  .venv/bin/python -I scripts/research/round9/crypto-statarb/test_lib.py
"""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402

P = object.__new__(lib.Panel)
P.O = np.array([[100, 50], [110, 50], [120, 50], [130, 50], [np.nan, 50]], float)
P.C = np.array([[105, 50], [115, 50], [125, 50], [135, 50], [np.nan, 50]], float)
P.Cf = np.array([[105, 50], [115, 50], [125, 50], [135, 50], [135, 50]], float)
P.F = np.array([[0.001, -0.0005]] * 5)
P.Ff = P.F.copy()
P.N = 5
P.cost = np.array([lib.side_cost("SOLUSDT"), lib.side_cost("BTCUSDT")])
assert abs(P.cost[0] - 0.0015) < 1e-12 and abs(P.cost[1] - 0.0007) < 1e-12  # 5 bps fee + 10 / 2 bps slippage

legs = [(0, 0.05), (1, -0.05)]
daily = np.zeros(P.N)
g, c, f, st = lib.trade_pnl(P, legs, 1, 3, 1.0, daily)
q0 = 0.05 / 110
assert abs(g - q0 * 20) < 1e-12
assert abs(c - (0.05 * 0.0015 + q0 * 130 * 0.0015 + 0.05 * 0.0007 * 2)) < 1e-12
f0 = -q0 * (110 + 120) * 0.001          # long pays a positive rate on days 1 and 2 (settlements in (open_1, open_3])
f1 = 2 * (0.05 * -0.0005)               # short pays a negative rate
assert abs(f - (f0 + f1)) < 1e-12 and not st
assert abs(daily.sum() - (g - c + f)) < 1e-12 and daily[0] == 0 and daily[4] == 0

g2, c2, f2, _ = lib.trade_pnl(P, legs, 1, 3, 2.0)
assert abs(c2 - 2 * c) < 1e-12 and abs(f2 - 2 * f) < 1e-12 and g2 == g   # both legs pay here: doubled

legs_r = [(0, -0.05), (1, 0.05)]        # reversed: both legs receive funding, kept at 1x under 2x costs
_, _, fr1, _ = lib.trade_pnl(P, legs_r, 1, 3, 1.0)
_, _, fr2, _ = lib.trade_pnl(P, legs_r, 1, 3, 2.0)
assert fr1 > 0 and abs(fr1 - fr2) < 1e-15

daily = np.zeros(P.N)                   # coin 0 has no open on day 4: stale exit at the day-3 close
g, c, f, st = lib.trade_pnl(P, [(0, 0.05)], 1, 4, 1.0, daily)
assert st and abs(g - q0 * 25) < 1e-12 and abs(daily.sum() - (g - c + f)) < 1e-12

d = np.array([0.01, -0.02, 0.005, 0.0])
assert abs(lib.max_dd(d) - (-0.02)) < 1e-12
print("test_lib ok")
