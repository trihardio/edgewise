"""Quarterly weight cut: forecast change of index weight by the two caps at the reference day against returns after it"""
from wts import *
Q = [s for s in me if int(str(days[s])[5:7]) in (2, 5, 8, 11)]; fac = np.ones(K); rows = []; AUM = {y: a * 1e9 for y, a in zip(range(2011, 2027), (30, 40, 50, 65, 75, 75, 95, 110, 130, 220, 330, 260, 330, 450, 560, 700))}      # shortcut: QQQ plus trackers, rough; scales all names of a date alike
def due(s):
    m = days[s].astype("datetime64[M]") + 1; d = np.arange(m.astype("datetime64[D]"), (m + 1).astype("datetime64[D]")); w = [x for x in d if pd.Timestamp(x).dayofweek == 4][2]; return ix(w, "right") - 6, ix(w, "right") - 1
X = np.cumprod(1 + np.nan_to_num(R), 0); L = np.log
for s in Q:
    v = mval(s); ok = np.isfinite(v) & (v > 0); wd = np.where(ok, v * fac, np.nan); wd /= np.nansum(wd); hit = (wd > .24).any() or np.nansum(wd[wd > .045]) > .48; dec = str(days[s])[5:7] == "11"; wn = cap(v) if hit or dec else wd; fn = np.where(ok, wn / np.where(ok, v, 1), 1); fac = np.where(ok, fn / np.nanmedian(fn[ok]), 1.); 
    a, e = due(s); 
    if e + 6 >= T: e6 = min(e + 5, T - 1)
    else: e6 = e + 5
    if e >= T: continue
    fl = (wn - wd) * AUM[yr[s]] / np.where(DV[s - 20:s].mean(0) > 0, DV[s - 20:s].mean(0), np.nan)
    for n in np.flatnonzero(ok & M[min(e, T - 1)] & (np.abs(wn - wd) > 1e-6)): rows.append((str(days[s])[:10], hit, nm[n], 1e4 * (wn - wd)[n], fl[n], X[a, n] / X[s, n] - 1, X[e, n] / X[a, n] - 1, X[e6, n] / X[e, n] - 1))
f = pd.DataFrame(rows, columns="d hit t dw flow pre mid post".split()); f = f[np.isfinite(f.flow)]; print("dates where the caps bind", f[f.hit].d.unique().tolist())
for k, w in (("caps bind", f.hit), ("all", f.hit | True)):
    g = f[w]
    for c in ("pre", "mid", "post"):
        r = g.groupby("d")[["flow", c]].corr(method="spearman").iloc[0::2, 1]; big = g.groupby("d").apply(lambda h: h[h.flow >= h.flow.quantile(.8)][c].mean() - h[h.flow <= h.flow.quantile(.2)][c].mean()); print(k, c, f"rank corr {r.mean():+.3f} t{r.mean()/r.std()*len(r)**.5:.1f} n{len(r)} | bought most less sold most {100*big.mean():+.2f}% t{big.mean()/big.std()*len(big)**.5:.1f}")
x = f[f.hit].sort_values("dw"); print("largest cuts", [(r.d[:7], r.t, round(r.dw)) for r in x.head(12).itertuples()])
