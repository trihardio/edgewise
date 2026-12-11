"""Assert-based self-checks of the two trade walkers on made-up bars.  .venv/bin/python -I scripts/research/crypto_round13/selftest.py"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402
import m5_listing as m5  # noqa: E402


def fake(o, h, l, c, fund_min=(), fund_rate=()) -> lib.Bars:  # noqa: E741
    b = object.__new__(lib.Bars)
    b.sym = "BTCUSDT"
    b.t = np.arange(1000, 1000 + len(o), dtype="int64")
    b.o, b.h, b.l, b.c = (np.asarray(x, float) for x in (o, h, l, c))
    b.f_t = np.asarray([m * 60_000 + 3 for m in fund_min], dtype="int64")
    b.f_v = np.asarray(fund_rate, float)
    return b


F, S2 = lib.FEE, lib.SLIP
# 1 long runs to a 2S target
b = fake([100] * 5, [100.1, 101, 103, 103, 103], [99.9, 99.5, 100, 100, 100], [100] * 5)
t = lib.walk(b, 1000, 1004, 1, 0.01)
assert t["why"] == "target", t
e = 100 * (1 + S2)
assert abs(t["exit"] - e * 1.02 * (1 - S2)) < 1e-9
assert abs(t["R"] - (t["exit"] / e - 1 - F * (1 + t["exit"] / e)) / 0.01) < 1e-9
# 2 a bar touching both stop and target: the stop
b = fake([100] * 3, [100, 103, 100], [100, 98, 100], [100] * 3)
assert lib.walk(b, 1000, 1002, 1, 0.01)["why"] == "stop"
# 3 time exit at the exit bar's open; funding at a stamp inside (entry, exit] charged to the long
b = fake([100, 100.2, 100.4, 100.6], [100.3] * 4, [99.95] * 4, [100] * 4, fund_min=[1002], fund_rate=[0.001])
t = lib.walk(b, 1000, 1003, 1, 0.01)
assert t["why"] == "time" and abs(t["fund"] - 0.001) < 1e-12 and t["exit"] == 100.6 * (1 - S2)
# 4 a short whose bar opens past the stop fills at that open
b = fake([100, 103, 103], [100.1, 104, 104], [99.9, 102, 102], [100, 103, 103])
t = lib.walk(b, 1000, 1002, -1, 0.01)
assert t["why"] == "stop" and abs(t["exit"] - 103 * (1 + S2)) < 1e-9
# 5 cluster t and bootstrap run
d = pd.DataFrame({"entry_time": pd.date_range("2024-01-01", periods=40, freq="12h", tz="UTC"), "R": np.r_[np.ones(20), -np.ones(20) * 0.5]})
assert np.isfinite(lib.day_t(d)) and lib.boot5(d) < d["R"].mean()

# M5 walker: short, half off at 1R, then the break-even stop
idx = pd.date_range("2025-01-01", periods=6, freq="1h", tz="UTC")
h1 = pd.DataFrame({"open": [100, 100, 95, 97, 99.8, 99.8], "high": [100.5, 100.2, 97, 99.9, 100.5, 100],
                   "low": [99.5, 94.9, 94.8, 96, 99, 99], "close": [100, 95, 96, 99, 99.8, 99.8]}, index=idx)
r = m5.walk(h1, pd.Series(dtype=float), 0, 100.0, 105.0, 90.0, False)
fill_p = 95 * (1 + m5.SLIP)
be = 100 * (1 - 2 * m5.FEE - 2 * m5.SLIP)
want = 0.5 * (100 - fill_p) - 0.5 * fill_p * m5.FEE + 0.5 * (100 - be * (1 + m5.SLIP)) - 0.5 * be * (1 + m5.SLIP) * m5.FEE - 100 * m5.FEE
assert r["reason"] == "stop" and abs(r["R"] - want / 5) < 1e-9, (r, want / 5)
print("selftest ok")
