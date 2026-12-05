"""Event study on TRAINING rows only: forward coin return (next open to close h bars later, no costs) after an extreme in a
relative feature, and the same minus BTC's, split by whether BTC is above its 200-day average. Exploration, not selection."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib, sim
P = sim.Panel()
X = P.X
n = P.n
o, c = np.asarray(P.o), np.asarray(P.c)
# BTC by date
bt = P.df[P.df.sym == "BTCUSDT"]
bo = bt["open"].reindex(P.t).to_numpy(); bc = bt["close"].reindex(P.t).to_numpy()
day = pd.Series(np.arange(n), index=P.t)
def fwd(h):
    j = np.arange(n)
    ok = (j + h < n) & (P.end >= np.minimum(j + h, n - 1)) & ~P.is_last
    jj = np.minimum(j + h, n - 1)
    r = np.where(ok, c[jj] / np.r_[o[1:], np.nan] - 1, np.nan)
    # BTC over the same dates: close at date(j)+h / open at date(j)+1
    dd = P.t[np.minimum(j + h, n - 1)]
    bcx = pd.Series(bt["close"]).reindex(dd).to_numpy()
    bnx = pd.Series(bt["open"]).reindex(P.t + pd.Timedelta("1D")).to_numpy()
    rb = np.where(ok, bcx / bnx - 1, np.nan)
    return r, rb
univ = P.X["top100"] & P.in_train
up = X["b_up200"] > 0.5
feats = [f for f in P.df.columns if f[:1] in "zhrdusp" and f not in ("sym",)]
rows = []
H = (3, 7, 14)
F = {h: fwd(h) for h in H}
for f in sorted(set(feats)):
    x = X[f]
    if x.dtype == bool or not np.isfinite(x[univ]).any():
        continue
    if f.startswith(("z", "h", "r")) and f[:2] not in ("rs", "rv", "ro") or f.startswith("zp"):
        pass
    for side, op, q in (("lo", "<", 0.03), ("hi", ">", 0.97)):
        thr = np.nanquantile(x[univ], q)
        m = univ & ((x < thr) if side == "lo" else (x > thr)) & np.isfinite(x)
        for h in H:
            r, rb = F[h]
            mm = m & np.isfinite(r) & np.isfinite(rb)
            if mm.sum() < 300:
                continue
            for reg, rm in (("all", mm), ("up", mm & up), ("dn", mm & ~up)):
                if rm.sum() < 100:
                    continue
                rows.append((f, side, round(float(thr), 3), h, reg, int(rm.sum()), float(np.mean(r[rm])), float(np.mean(r[rm] - rb[rm]))))
df = pd.DataFrame(rows, columns=["feat", "side", "thr", "h", "reg", "n", "coin_ret", "excess"])
df.to_csv(lib.OUT / "explore1.csv", index=False)
print(len(df))
# baseline: unconditional
for h in H:
    r, rb = F[h]; mm = univ & np.isfinite(r) & np.isfinite(rb)
    print("BASE", h, mm.sum(), round(r[mm].mean(), 4), round((r[mm]-rb[mm]).mean(), 4))
