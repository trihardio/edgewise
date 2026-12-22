"""4-hour perp panel (open, high, low, close, qv, funding) from round 16's checked 1h bars, dead coins included."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[1] / "round16/p2_data")); sys.path.insert(0, str(HERE.parents[1] / "round16/p2_crypto"))
import lib, panel  # noqa: E402
u = lib.universe(); grid = pd.date_range("2020-01-01", "2026-11-30 20:00", freq="4h", tz="UTC"); n = len(grid); names, A = [], {k: [] for k in ("open", "high", "low", "close", "qv", "fund")}
for ex, sym in zip(u["exchange"], u["symbol"]):
    try: h = panel.load(sym, "1h", ex)
    except FileNotFoundError: continue
    if h.empty: continue
    g = h.groupby(h.index.floor("4h")); names.append(f"{ex}:{sym}")
    for k, v in (("open", g["open"].first()), ("high", g["high"].max()), ("low", g["low"].min()), ("close", g["close"].last()), ("qv", g["quote_volume"].sum())): A[k].append(v.reindex(grid).to_numpy(np.float32))
    f = lib.funding(ex, sym); z = np.zeros(n, np.float32)
    if f is not None and len(f):
        i = pd.DatetimeIndex(f.index); i = i.tz_localize("UTC") if i.tz is None else i
        i = (i.round("min") - pd.Timedelta(minutes=1)).floor("4h")        # a stamp at 08:00 is paid by whoever held the 04:00 bar
        z = pd.Series(f.to_numpy(float), i).groupby(level=0).sum().reindex(grid).fillna(0).to_numpy(np.float32)
    A["fund"].append(z)
for k, v in A.items(): pd.DataFrame(np.column_stack(v), grid, names).to_parquet(HERE / f"data/p4_{k}.parquet"); print(k, len(names))
