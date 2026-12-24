"""Hour walk of every slice coin-week, both ways. Entry at the open of 04:00 UTC of d+1, out at the open of 04:00 seven days later.
data/fwd.npz: X (day, coin) long 7-day return after funding; up/dn the furthest log move against/for in usual moves; L/Sh (day, coin, 7) profit a unit of entry notional
between 04:00 marks, before trading costs, with stop and target of the year; LX/SX traded value at the exit; LK/SK 0 time 1 stop 2 target."""
from pathlib import Path
import os, sys, numpy as np, pandas as pd; HR = int(os.environ.get("HOUR", 4)); NAME = os.environ.get("FWD", "fwd.npz")
H = Path(__file__).resolve().parent; D = H / "data"
z = np.load(D / "panel.npz"); days = pd.DatetimeIndex(z["days"]); co = pd.read_parquet(D / "coins.parquet"); q = np.load(D / "slice.npz"); U, um = q["U"], np.maximum(q["um"], .05)
A, N, H0 = (co[k].to_numpy() for k in ("a", "n", "h0")); hb = np.memmap(D / "h.bin", "float32", "r").reshape(-1, 6)
nd, nc = U.shape; X, FU, up, dn = (np.full((nd, nc), np.nan, "float32") for _ in range(4)); T = 168
def window(i, js):  # hours 04:00 d+1 .. 04:00 d+8 (169 bars); after a coin's last trade: flat at its last close
    s = (i + 1) * 24 + HR - H0[js]; w = s[:, None] + np.arange(T + 1); m = np.minimum(w, N[js][:, None] - 1); B = hb[A[js][:, None] + np.maximum(m, 0)].astype("float64")
    late = w > N[js][:, None] - 1; c = B[:, :, 3].copy()
    for k in range(4): B[:, :, k] = np.where(late, c, B[:, :, k])
    B[:, :, 5] = np.where(late, 0, B[:, :, 5]); ok = (s >= 0) & (s < N[js]); return B, ok
last = min(nd, np.flatnonzero(days == "2026-12-20")[0] + 1); full = np.flatnonzero(days == "2026-12-13")[0]
for i in range(150, full + 1):
    js = np.flatnonzero(U[i]); 
    if not len(js): continue
    B, ok = window(i, js); js, B = js[ok], B[ok]; P0 = B[:, 0, 0]; f = B[:, 1:, 5] * B[:, 1:, 0] / P0[:, None]  # funding of stamps after entry up to the exit hour
    X[i, js] = B[:, T, 0] / P0 - 1; FU[i, js] = f.sum(1); up[i, js] = np.log(B[:, :T, 1].max(1) / P0) / um[i, js]; dn[i, js] = np.log(P0 / B[:, :T, 2].min(1)) / um[i, js]
yr = days.year.to_numpy(); lev = {}
for y in range(2021, 2027):
    m = (yr < y)[:, None] & np.isfinite(up); m[np.flatnonzero(yr < y)[-9:]] = False
    lev[y] = [float(np.quantile(up[m], .95)), float(np.quantile(up[m], .98)), float(np.quantile(dn[m], .95)), float(np.quantile(dn[m], .98))]
print("levels in usual moves: up 1/20, up 1/50, down 1/20, down 1/50", {k: np.round(v, 2).tolist() for k, v in lev.items()})
R = {k: np.zeros((nd, nc, 7), "float32") for k in ("L", "S", "N")}; XV = {k: np.zeros((nd, nc), "float32") for k in ("L", "S")}; XD = {k: np.zeros((nd, nc), "int8") for k in ("L", "S")}; XK = {k: np.full((nd, nc), -1, "int8") for k in ("L", "S")}
gap = 0; ns = 0
for i in range(np.flatnonzero(days == "2020-12-31")[0], last):
    js = np.flatnonzero(U[i]); B, ok = window(i, js); js, B = js[ok], B[ok]; P0 = B[:, 0, 0]; o, h, l = (B[:, :T, k] / P0[:, None] for k in (0, 1, 2)); f = B[:, :, 5] * B[:, :, 0] / P0[:, None]; f[:, 0] = 0
    u20, u50, d20, d50 = lev[days[min(i + 1, nd - 1)].year]; u = um[i, js]; end = B[:, T, 0] / P0
    cn = np.zeros((len(js), 8)); cq = np.cumsum(f, 1)
    for d in range(1, 8): cn[:, d] = (o[:, d * 24] if d < 7 else end) - 1 - cq[:, d * 24]
    R["N"][i, js] = np.diff(cn, axis=1)  # long, no stop, no target
    for k, sg, st, tg in (("L", 1, np.exp(-d50 * u), np.exp(u20 * u)), ("S", -1, np.exp(u50 * u), np.exp(-d20 * u))):
        hs = l <= st[:, None] if sg > 0 else h >= st[:, None]; ht = h >= tg[:, None] if sg > 0 else l <= tg[:, None]
        a = np.where(hs.any(1), hs.argmax(1), T); b = np.where(ht.any(1), ht.argmax(1), T); t = np.minimum(a, b); kind = np.where(t == T, 0, np.where(a <= b, 1, 2)); r_ = np.arange(len(js)); oo = o[r_, np.minimum(t, T - 1)]
        w1 = np.minimum(st, oo) if sg > 0 else np.maximum(st, oo); w2 = np.maximum(tg, oo) if sg > 0 else np.minimum(tg, oo); w2 = np.where(t == 0, tg, w2)
        px = np.where(kind == 0, end, np.where(kind == 1, w1, w2)); gap += int(((kind == 1) & (w1 != st)).sum()); ns += int((kind == 1).sum())
        cf = np.concatenate([np.cumsum(f, 1)], 1); cum = np.zeros((len(js), 8))
        for d in range(1, 8):
            hh = d * 24; mk = o[:, hh] if d < 7 else end; dead = t < hh; cum[:, d] = sg * (np.where(dead, px, mk) - 1 - np.where(dead, cf[r_, np.minimum(t, T)], cf[:, hh]))
        R[k][i, js] = np.diff(cum, axis=1); XV[k][i, js] = px; XD[k][i, js] = np.minimum(t // 24, 6); XK[k][i, js] = kind
np.savez_compressed(D / NAME, X=X, FU=FU, up=up, dn=dn, L=R["L"], S=R["S"], N=R["N"], LX=XV["L"], SX=XV["S"], LD=XD["L"], SD=XD["S"], LK=XK["L"], SK=XK["S"])
print("coin-weeks", int(np.isfinite(X).sum()), "stops", ns, "gapped", gap); y = yr
print("mean 7-day move and funding by year", {int(k): (round(float(np.nanmean(X[y == k])), 4), round(float(np.nanmean(FU[y == k])), 4)) for k in range(2020, 2027)})
