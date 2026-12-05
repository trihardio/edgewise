"""Self-check of the research basis(n): causal (a premium hour that closes after a bar's close never changes that bar)
and equal to a plain loop on a few bars. Synthetic premium, no market data.

  .venv/bin/python -I scripts/research/crypto_round7/basis/test_basis.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402

rng = np.random.default_rng(1)
h = pd.date_range("2021-01-01", periods=24 * 40, freq="1h", tz="UTC")
prem = pd.Series(rng.normal(0, 1e-3, len(h)), index=h).drop(h[100:130])  # a gap of 30 hours
for tf, step in (("1d", "1D"), ("4h", "4h")):
    bars = pd.DataFrame({"close": 1.0}, index=pd.date_range("2021-01-03", periods=60 if tf == "1d" else 200, freq=step, tz="UTC"))
    bars = bars[bars.index + pd.Timedelta(step) <= h[-1]]
    for n in (1 / 24, 1, 3):
        full = lib.basis_series(bars, n, prem)
        for j in range(0, len(bars), 7):
            close = bars.index[j] + pd.Timedelta(step)
            cut = lib.basis_series(bars, n, prem[prem.index + pd.Timedelta("1h") <= close])  # only hours closed by then
            a, b = full.iloc[j], cut.iloc[j]
            assert (np.isnan(a) and np.isnan(b)) or abs(a - b) < 1e-12, (tf, n, j, a, b)
            w = prem[(prem.index + pd.Timedelta("1h") <= close) & (prem.index + pd.Timedelta("1h") > close - pd.Timedelta(days=n))]
            want = 100 * w.mean() if close - pd.Timedelta(days=n) >= prem.index[0] and len(w) else np.nan
            assert (np.isnan(a) and np.isnan(want)) or abs(a - want) < 1e-12, (tf, n, j, a, want)
print("basis_series: causal and equal to the loop definition on 1d and 4h bars")
