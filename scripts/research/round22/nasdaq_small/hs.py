"""Half-spread known each evening for every stock (Abdi-Ranaldo over 60 sessions of highs, lows, closes) -> data/HS.npy (T x N, float32), missing where Yahoo has no bars; and the size-group median by month -> data/hsmed.npy.
What a trade is charged: the larger of its own figure and its size group's median; no figure (dead names) = 1.5 x the median."""
from lib22 import *
c = duckdb.connect(); c.execute("set threads=2; set memory_limit='700MB'"); syms = {str(s): j for j, s in enumerate(YS) if s and SRC[j] == 1}; X = np.lib.format.open_memmap(W / "HS.tmp.npy", "w+", "f4", (T, N), fortran_order=True); X[:] = np.nan; S = sorted(syms)
for a in range(0, len(S), 600):
    c.register("w", pd.DataFrame({"sym": S[a:a + 600]})); y = c.execute(f"select sym,d,h,l,c from '{F19}/yh.parquet' join w using(sym) where d>='2009-12-01' and h>0 and l>0 and v>0 order by sym,d").df()
    y["i"] = np.searchsorted(days, y.d.values.astype("datetime64[D]")); y = y[y.i < T]; lc, et = np.log(y.c.values.astype("f8")), (np.log(y.h.values.astype("f8")) + np.log(y.l.values.astype("f8"))) / 2; same = np.r_[y.sym.values[1:] == y.sym.values[:-1], False]; nx = np.r_[et[1:], 0]
    y["x"] = np.where(same, (lc - et) * (lc - nx), np.nan); y["x"] = y.groupby("sym").x.shift(1)   # the pair (t-1, t) is known on evening t
    v = y.groupby("sym").x.rolling(60, min_periods=20).mean().values; hs = np.sqrt(np.maximum(4 * v, 0)) / 2
    for s, g in y.assign(hs=hs).groupby("sym"): col = pd.Series(g.hs.values, g.i.values).groupby(level=0).last().reindex(range(T)).ffill(limit=5).values; X[:, syms[s]] = col
X.flush(); del X; (W / "HS.tmp.npy").rename(W / "HS.npy"); X = np.load(W / "HS.npy", mmap_mode="r")
G = lambda mc: np.clip(((np.log10(np.where(mc > 0, mc, np.nan)) - 7) * 4), 0, 14); med = np.full((T, 15), np.nan)
for t in range(260, T, 21):
    m = np.array(MC[t]); h = np.array(X[t]); ok = np.isfinite(m) & (m > 1e6) & np.isfinite(h); g = G(m[ok]).astype(int)
    for q in range(15):
        z = h[ok][g == q]
        if len(z) > 15: med[t:t + 21, q] = np.median(z)
med = pd.DataFrame(med).bfill().ffill().ffill(axis=1).bfill(axis=1).values; np.save(W / "hsmed.npy", med); print("median half-spread % by size group (10m x 10^(q/4))", (100 * np.median(med[yr >= 2014], 0)).round(2))
