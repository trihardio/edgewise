"""Every closed minute with perp <= -1.5% against spot and $5k+ on both legs, with the fills that follow. Usage: events.py sealed|design
Raw input: 1-minute bars already on disk (round17/gap/cache/m1b.part* or m1a.part*). Writes cache/<mode>_ev.parquet.
fill k = mean of open/high/low/close of both legs in the k-th minute after the decision minute (the next minute both traded, same day)."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).resolve().parent
mode = sys.argv[1]
R = []
src = [*sorted((H.parents[1] / "round17/gap/cache").glob({"sealed": "m1b.part*", "design": "m1a.part*"}[mode])), *sorted((H / "cache").glob(f"{mode}_x1m*.parquet"))]
for f in src:
    d = pd.read_parquet(f).sort_values(["sym", "t"], ignore_index=True)
    t = pd.DatetimeIndex(d.t).as_unit("ns").asi8 // 60_000_000_000
    key = d.sym.astype("category").cat.codes.to_numpy().astype(np.int64) * 10_000_000 + t // 1440          # coin-day
    both = np.isfinite(d.pc.to_numpy()) & np.isfinite(d.sc.to_numpy())
    vs, vp = (d[["so", "sh", "sl", "sc"]].mean(axis=1).to_numpy(), d[["po", "ph", "pl", "pc"]].mean(axis=1).to_numpy())
    g = (d.pc / d.sc - 1).to_numpy()
    nxt = np.where(both, np.arange(len(d)), len(d)); nxt = np.minimum.accumulate(nxt[::-1])[::-1]   # next row where both legs traded
    i = np.flatnonzero(both & (g <= -.015) & (d.pq.to_numpy() >= 5e3) & (d.sq.to_numpy() >= 5e3))
    e = dict(sym=d.sym.to_numpy()[i], tmin=t[i], g=g[i])
    for k in (1, 2, 6, 16):
        j = np.minimum(i + k, len(d) - 1); j = np.minimum(nxt[j], len(d) - 1)
        ok = key[j] == key[i]
        e[f"s{k}"], e[f"p{k}"] = np.where(ok, vs[j], np.nan), np.where(ok, vp[j], np.nan)
        if k == 1:
            e["wait"] = np.where(ok, t[j] - t[i], -1); e["ws"], e["wp"] = d.sl.to_numpy()[j], d.ph.to_numpy()[j]
    R.append(pd.DataFrame(e))
e = pd.concat(R, ignore_index=True).drop_duplicates(["sym", "tmin"]).sort_values(["tmin", "sym"], ignore_index=True)
e = e[e.s1.notna()]
e.to_parquet(H / f"cache/{mode}_ev.parquet", index=False)
print(mode, len(e), e.sym.nunique(), "gap", e.g.mean().round(4), "fill1", (e.p1 / e.s1 - 1).mean().round(4), "wait>1", (e.wait > 1).mean().round(4))
