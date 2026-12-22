"""1m picture around the stamp: mean open price relative to 1 minute before the stamp, by minute, for deep negative previous rates."""
import pathlib, numpy as np, pandas as pd
H = pathlib.Path(__file__).parent; x = pd.read_parquet(H / "data/fund_path.parquet"); x = x[(x.qv24 > 1e6) & (x.prev <= -.0075)].reset_index(drop=True)
OFF = np.arange(-60, 121); M = np.full((len(x), len(OFF)), np.nan, "float32"); HI = M.copy(); LO = M.copy(); Q = M.copy(); cache = {}
def bars(sym, d):
    k = (sym, d)
    if k not in cache:
        if len(cache) > 6: cache.clear()
        f = H / f"data/m1/{sym}_{d}.parquet"; b = pd.read_parquet(f) if f.exists() else None
        if b is not None: b["t"] = np.where(b.t > 1e14, b.t // 1000, b.t)
        cache[k] = b
    return cache[k]
for n, (sym, t) in enumerate(zip(x.sym, x.t)):
    p = [bars(sym, str(d)) for d in sorted({(t - pd.Timedelta("60min")).date(), (t + pd.Timedelta("120min")).date()})]; p = [b for b in p if b is not None]
    if not p: continue
    b = pd.concat(p); o = ((b.t.values - int(t.timestamp() * 1000)) // 60000); k = (o >= -60) & (o <= 120); i = o[k].astype(int) + 60
    M[n, i], HI[n, i], LO[n, i], Q[n, i] = b.o.values[k], b.h.values[k], b.l.values[k], b.qv.values[k]
np.savez_compressed(H / "data/m1_paths.npz", M=M, HI=HI, LO=LO, Q=Q); x.to_parquet(H / "data/m1_events.parquet"); print(len(x), np.isfinite(M[:, 60]).sum())
