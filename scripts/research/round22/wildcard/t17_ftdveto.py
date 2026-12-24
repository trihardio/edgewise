"""Fails to deliver as a do-not-buy list inside Filing Drift (paper form and the fresh form of lab us_books_2, their simulator, read only), against random lists of the same size."""
import sys, io, contextlib
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent / "us_books_2"))
from us import *
import fd; from hedge import hedge, full
L, _ = fd.load(); B = fd.book(L); own = np.load(H.parent / "us_books_2/data/rel_age.npy"); stale = np.nan_to_num(own, nan=-1) >= 3
f = pd.read_parquet(H / "data/ftd_half.parquet"); f["t"] = np.searchsorted(days, f.known.values.astype("datetime64[D]")); f = f[(f.t > 30) & (f.t < T)]; P, MC, DV = arr("P"), arr("MC"), np.load(H.parents[1] / "round19/us_factory/data/DV20.npy", mmap_mode="r")
ts = np.array(sorted(f.t.unique())); RK = {}
for t, x in f.groupby("t"):
    with np.errstate(all="ignore"):
        s = np.zeros(P.shape[1]); s[x.j.values] = x.q.values; v = np.array(DV[t - 1]) / np.array(P[t - 1]); s = s / (10 * v); mc = np.nan_to_num(np.array(MC[t - 1])); m = (mc >= 5e7) & (mc < 2e9) & (np.nan_to_num(np.array(DV[t - 1])) > 1e5) & np.isfinite(s)
    r = np.full(len(s), np.nan); r[m] = pd.Series(s[m]).rank(pct=True, method="max").values; RK[t] = r
i, j = np.maximum(L["i"], 0), L["j"].astype(int); k = np.searchsorted(ts, i, "right") - 1; rk = np.array([RK[ts[a]][b] if a >= 0 and c - ts[a] < 30 else np.nan for a, b, c in zip(k, j, i)]); y = yr[i]
pool = np.flatnonzero(L["ok"] & (L["mc"] >= 5e7) & (L["mc"] < 2e9) & (L["g"] > .97) & (y >= 2014)); print("picks", len(pool), "with a rank", np.isfinite(rk[pool]).mean().round(2), "| share in the top tenth", (rk[pool] > .9).mean().round(3), flush=True)
fw = B.fwd(21); 
try:
    x = np.asarray(fw); x = x[0] if x.ndim > 1 and x.shape[0] < 5 else x
    for a, b in ((0, .5), (.5, .8), (.8, .9), (.9, 1.01)): q = pool[(rk[pool] > a) & (rk[pool] <= b)]; print(f"  fails rank {a}-{b}: {len(q)} picks, 21 sessions {np.nanmean(x[q])*100:+.1f}% (median {np.nanmedian(x[q])*100:+.1f})")
except Exception as e: print("fwd", type(fw), e)
rng = np.random.default_rng(3)
for lab, keep0 in (("paper", np.ones(len(j), bool)), ("fresh", ~stale)):
    M, I = fd.grid(B, L, keep0); b = chain(M, pick(M)); hb = hedge(*full(M, I))[0]; show(lab, b); show(lab + " hedged", hb)
    for thr in (.8, .9, .95):
        bad = np.nan_to_num(rk) > thr; M, I = fd.grid(B, L, keep0 & ~bad); r = chain(M, pick(M)); show(f"{lab}, no fails over {thr}", r); print("     ", dl(r, b), "flagged", bad[pool].sum(), flush=True)
        if thr == .9:
            z = []
            for _ in range(25):
                u = np.zeros(len(j), bool)
                for yy in np.unique(y[pool]): p = pool[y[pool] == yy]; c = bad[p].sum(); u[rng.choice(p[~bad[p]], min(c, (~bad[p]).sum()), replace=False)] = True
                M_, _ = fd.grid(B, L, keep0 & ~u); z.append(stats(chain(M_, pick(M_)))["cagr"])
            print(f"      25 random lists: mean {np.mean(z):.1f}, best {max(z):.1f}, beaten {100*np.mean(np.array(z) < stats(r)['cagr']):.0f}%", flush=True)
