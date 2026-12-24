"""Venue Fade: what do the first minutes cost, and is 00:00 the right hour?  The reviewer's book with the entry price of minute m, then with the entry k hours off."""
import numpy as np, pandas as pd
import veto as X
from veto import *
F = X.all_events(); f = pd.read_parquet(D / "fills.parquet"); f["k"] = f.t.astype(str) + f.sym; SH = {}
old = X.leg2
def leg_late(e, H, hed, stop, fx, mult=1.0):
    k0 = (int(e.i), int(e.j), H, hed, stop, NOW, mult)
    if k0 in X.LEG: return X.LEG[k0]
    m = SH.get((int(e.i), e.sym), MEAN); i, j = int(e.i), int(e.j)
    v = old(e, H, hed, stop, None, mult)
    if v is None: X.LEG[k0] = None; return None
    # a short sold m above the 00:00 price earns m more on the whole leg; the 30% stop then sits m higher, which is left out (it moves 1 in 50 legs)
    w = v + m; X.LEG[k0] = w; return w
def go(name, E):
    c, pk, R = X.chain(E); q = R[("UBC", 14, True, True, False)][0]["2022":]; print(f"{name:32} chain", {k: round(float(v), 2) for k, v in st(c).items()}, {k: float(v) for k, v in yr(c).items()}, "| 2026 version since 2022", {k: round(float(v), 2) for k, v in st(q).items()}, flush=True); return c, q
def moved(k):
    r = []
    for e in F.itertuples():
        i, j = int(e.i) + k, int(e.j); w = np.nansum(np.asarray(qv[i-72:i, j]))
        if i < 73 or i >= N or not np.isfinite(op[i, j]) or w < 3e6: continue
        r.append((i, e.ven, e.sym, j, float(cl[i-1, j] / op[i-72, j] - 1), w, 0., 0.))
    return pd.DataFrame(r, columns=F.columns).sort_values(["i", "qv"], ascending=[True, False]).reset_index(drop=True)
if __name__ == "__main__":
    base, _ = go("00:00 sharp (as tested)", F); X.leg2 = leg_late
    T = {str(t): i for i, t in enumerate(T0)}; idx = [T0.searchsorted(t) for t in f.t]
    out = {"base": base}
    for m in ("m1", "m3", "m6", "m10", "m30", "m60"):
        NOW, MEAN = m, float(f[m].mean()); SH = {(int(i), s): float(x) for i, s, x in zip(idx, f.sym, f[m])}; out[m], _ = go(f"{m[1:]} minutes later", F)
    X.leg2 = old
    for k in (-12, -6, -3, -2, -1, 1, 2, 3, 6, 12): X.LEG.clear(); out[f"h{k}"], _ = go(f"entry {k:+d} hours", moved(k))
    x = pd.DataFrame({k: [float(op[int(e.i) + k, int(e.j)] / op[int(e.i), int(e.j)] - 1) for e in F.itertuples() if e.i > 200] for k in (-12, -6, -3, -2, -1, 1, 2, 3, 6, 12)}); print("mean price against 00:00, %", (100 * x.mean()).round(2).to_dict(), "t", (x.mean() / x.std() * len(x) ** .5).round(1).to_dict())
    pd.DataFrame(out).to_csv(D / "late.csv")
