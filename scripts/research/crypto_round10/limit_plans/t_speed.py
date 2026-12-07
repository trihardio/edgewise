"""Timing probe: hunt.confirmations on one 499-bar window, and the D-157 walk, for one coin (no results written)."""
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts" / "research"), str(ROOT / "scripts/research/crypto_round7/limits_hist")]
import pandas as pd  # noqa: E402

import crypto_pit_data as P  # noqa: E402
from edgewise.screener import hunt  # noqa: E402

d = P.load("SOLUSDT", "1h")
d = d[d["volume"] > 0][["open", "high", "low", "close", "volume"]]
cfg = {"volatility_regime": [10, 90]}
t = time.time()
n = 0
for i in range(3000, 3000 + 24 * 40, 24):
    w = d.iloc[i - 498: i + 1]
    for side in ("long", "short"):
        hunt.confirmations(w, side, cfg, 0.01)
        n += 1
print(f"confirmations: {1000 * (time.time() - t) / n:.1f} ms per call ({n} calls)")
