"""Slim copies of the feature frames (only the columns the rules read; float32 where no price is compared to a
fill) to keep memory low on an 8 GB machine shared with other workstreams."""
import pandas as pd

import lib

KEEP64 = ["c", "rng_hi", "rng_lo", "c_prev5"]
KEEP32 = ["ret30", "ret60", "atr", "zoi30", "zoi60", "zsh30", "zsh60", "fast"]
for s in lib.SYMS:
    F = pd.read_parquet(lib.OUT / f"feat_{s}.parquet", columns=KEEP64 + KEEP32 + ["oi_ok", "regime", "D"])
    for c in KEEP32:
        F[c] = F[c].astype("float32")
    F["regime"] = F["regime"].astype("category")
    F["oi_ok"] = F["oi_ok"].fillna(False).astype(bool)
    F.to_parquet(lib.OUT / f"feat_slim_{s}.parquet")
    print(s, F.shape, round(F.memory_usage(deep=True).sum() / 1e6), "MB")
