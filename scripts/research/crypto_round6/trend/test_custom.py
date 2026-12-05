"""Checks: market series are causal (a value never changes when later bars are removed) and sane."""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np, pandas as pd
import common as C
import custom
T = custom.TAB
print(T.describe().T[["count", "mean", "min", "max"]].round(3).to_string())
print("first valid:", {c: str(T[c].first_valid_index().date()) for c in T})
# causality: rebuild breadth/altbtc with every bar after a cut date removed, compare up to the cut
cut = pd.Timestamp("2021-05-15", tz="UTC")
orig = C.safe_load
C.safe_load = lambda s, tf="1d": (lambda d: None if d is None else d[d.index <= cut])(orig(s, tf))
custom._CACHE = C.OUT / "_tmp_cut.parquet"
T2 = custom.build.__wrapped__() if hasattr(custom.build, "__wrapped__") else custom.build()
custom._CACHE.unlink()
a, b = T.loc[:cut], T2.loc[:cut]
print("causal max abs diff:", {c: float(np.nanmax(np.abs(a[c] - b[c]))) for c in ["brd20", "brd50", "brd200", "altbtc", "stable"]})
