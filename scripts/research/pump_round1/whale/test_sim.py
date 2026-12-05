"""Hand-checked cases for sim.simulate on a synthetic 1-coin panel (costs off except where stated)."""

import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sim  # noqa: E402


def panel(o, h, l, c, fr=None):
    n = len(o)
    return SimpleNamespace(o=np.array(o, float), h=np.array(h, float), l=np.array(l, float), c=np.array(c, float),
                           atr14=np.full(n, 2.0), fr=np.array(fr if fr else [0.0] * n, float), fok=np.ones(n, bool),
                           end=np.full(n, n - 1), major=np.zeros(n, bool), code=np.zeros(n, np.int64))


sim.FEE, sim.SLIP_ALT = 0.0, 0.0
# long, entry 100 at bar 1, dist 10: bar 2 high 125 hits 2R target
P = panel([99, 100, 101, 102], [99, 103, 125, 103], [99, 99, 100, 101], [99, 101, 102, 102])
r = sim.simulate(P, [1], 1, [10.0], {"ts": 3, "tg": "rr2"})
assert abs(r["r"][0] - 2.0) < 1e-9 and r["why"][0] == 5 and r["k"][0] == 1, r
# short, entry 100, dist 10: bar 2 high 111 stops at 110 -> -1R
P = panel([99, 100, 101, 102], [99, 103, 111, 103], [99, 99, 100, 101], [99, 101, 102, 102])
r = sim.simulate(P, [1], -1, [10.0], {"ts": 3, "tg": "rr2"})
assert abs(r["r"][0] + 1.0) < 1e-9 and r["why"][0] == 0, r
# short gap through the stop: open 115 -> -1.5R
P = panel([99, 100, 115, 102], [99, 103, 116, 103], [99, 99, 114, 101], [99, 101, 115, 102])
r = sim.simulate(P, [1], -1, [10.0], {"ts": 3, "tg": "rr2"})
assert abs(r["r"][0] + 1.5) < 1e-9, r
# long, partial 50% at 1R on bar 1 (high 111), break-even from bar 2, bar 2 low 99 -> stopped at entry: +0.5R
P = panel([99, 100, 105, 102], [99, 111, 106, 103], [99, 99, 99, 101], [99, 105, 100, 102])
r = sim.simulate(P, [1], 1, [10.0], {"ts": 3, "tg": "rr3", "parts": [(1.0, 0.5)], "be": 1.0})
assert abs(r["r"][0] - 0.5) < 1e-9 and r["why"][0] == 0, r
# time stop: ts 2 -> exit at the open of bar 3 (offset 2) = 102 -> +0.2R
P = panel([99, 100, 101, 102, 103], [99, 101, 102, 103, 104], [99, 99, 100, 101, 102], [99, 100, 101, 102, 103])
r = sim.simulate(P, [1], 1, [10.0], {"ts": 2, "tg": "none"})
assert abs(r["r"][0] - 0.2) < 1e-9 and r["why"][0] == 2, r
# funding: long, settlement +1% in bar 2 (offset 1), exit at open of offset 2 -> pays 0.01*101 = 1.01 -> 0.2 - 0.101
P = panel([99, 100, 101, 102, 103], [99, 101, 102, 103, 104], [99, 99, 100, 101, 102], [99, 100, 101, 102, 103],
          fr=[0, 0, 0.01, 0, 0])
r = sim.simulate(P, [1], 1, [10.0], {"ts": 2, "tg": "none"})
assert abs(r["r"][0] - (0.2 - 0.101)) < 1e-9, r
r = sim.simulate(P, [1], -1, [10.0], {"ts": 2, "tg": "none"})
assert abs(r["r"][0] - (-0.2 + 0.101)) < 1e-9, r
# fees: 0.05% a side, no slippage, long 100 -> 102 time exit: (2 - 0.05 - 0.051) / 10
sim.FEE = 0.0005
r = sim.simulate(panel([99, 100, 101, 102, 103], [99, 101, 102, 103, 104], [99, 99, 100, 101, 102],
                       [99, 100, 101, 102, 103]), [1], 1, [10.0], {"ts": 2, "tg": "none"})
assert abs(r["r"][0] - (2 - 0.05 - 0.051) / 10) < 1e-9, r
print("sim checks ok")
