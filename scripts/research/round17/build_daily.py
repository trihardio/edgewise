"""Round 17: one daily panel (UTC) for every coin, dead ones included, from round 16's checked 1h bars and real funding.

Writes data/<field>.parquet, days x coins, float32. A coin is NaN before its first and after its last traded bar.
`fund` = sum of the funding rates paid that UTC day (positive: longs pay shorts).
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "round16/p2_data"))
sys.path.insert(0, str(HERE.parent / "round16/p2_crypto"))
import lib  # noqa: E402
import panel  # noqa: E402

u = lib.universe()
out: dict[str, dict[str, pd.Series]] = {k: {} for k in ("open", "high", "low", "close", "qv", "taker", "fund", "nbars")}
for ex, sym in zip(u["exchange"], u["symbol"]):
    try:
        h = panel.load(sym, "1h", ex)
    except FileNotFoundError:
        print("no bars", ex, sym)
        continue
    if h.empty:
        continue
    g = h.groupby(h.index.floor("D"))
    key = f"{ex}:{sym}"
    out["open"][key] = g["open"].first()
    out["high"][key] = g["high"].max()
    out["low"][key] = g["low"].min()
    out["close"][key] = g["close"].last()
    out["qv"][key] = g["quote_volume"].sum()
    out["nbars"][key] = g.size()
    out["taker"][key] = (h["taker"] * h["quote_volume"]).groupby(h.index.floor("D")).sum(min_count=1) / g["quote_volume"].sum()
    f = lib.funding(ex, sym)
    if f is not None and len(f):
        f = f if isinstance(f, pd.Series) else f.iloc[:, -1]
        idx = pd.DatetimeIndex(f.index)
        idx = idx.tz_localize("UTC") if idx.tz is None else idx
        out["fund"][key] = pd.Series(f.to_numpy(float), idx).groupby(idx.floor("D")).sum()
for k, d in out.items():
    m = pd.DataFrame(d).sort_index().astype(np.float32)
    m.to_parquet(HERE / "data" / f"{k}.parquet")
    print(k, m.shape, m.index[0].date(), m.index[-1].date(), f"filled {m.notna().to_numpy().mean():.2f}")
