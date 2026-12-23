"""Same strong-stock list, split by whether the siblings (business group; four-letter sub-industry; learned peers) are in an uptrend too."""
from ln import *
import glob
p = load("2005-01-01", ("O", "Cf", "U", "v20", "sec", "br")); idx, U, pos = p["idx"], p["U"], p["pos"]; T, N = U.shape; C = pd.DataFrame(p["Cf"]); lg = np.log(p["Cf"]); mv5 = np.vstack([np.full((5, N), np.nan), lg[5:] - lg[:-5]])
s = {}
for f in sorted(glob.glob(str(ME.parents[1] / "round18/idx_new/cache/ratio_2*.parquet"))):
    t = pd.read_parquet(f); 
    if "subIndustryCode" in t: s |= dict(zip(t.code.astype(str), t.subIndustryCode))
sub = np.array([str(s.get(c, "?") or "?") for c in p["cols"]]); print("sub-industries", len(set(sub)), "unknown", (sub == "?").sum()); np.save(D / "sub.npy", sub)
r = C.pct_change().clip(-.35, .35); sm = np.where(U, (C / C.shift(252) - 1).to_numpy() / r.rolling(250, min_periods=200).std().to_numpy(), np.nan); hi = (C / C.rolling(250, min_periods=200).max()).to_numpy(); m50, m200 = C.rolling(50, min_periods=45).mean().to_numpy(), C.rolling(200, min_periods=180).mean().to_numpy(); up = np.where(np.isfinite(m50), p["Cf"] > m50, np.nan)
rk = pd.DataFrame(sm).rank(axis=1, pct=True).to_numpy(); L = U & (rk > .8) & (hi > .93) & (p["Cf"] > m50) & (m50 > m200) & (mv5 < .2) & (p["br"] > .4)[:, None]
def others(q, A, need):                                        # mean over the other members of the group
    n = (q & np.isfinite(A)).sum(1)[:, None]; t = np.nansum(np.where(q, A, 0), 1)[:, None]; return np.where(q & (n >= need + 1), (t - np.nan_to_num(A)) / np.maximum(n - 1, 1), np.nan)
S = np.full((T, N), np.nan, "float32"); G = S.copy()
for k in set(sub) - {"?", ""}: q = U & (sub == k); S = np.where(q, others(q, up, 2), S)
gz = np.load(D / "gmask.npz", allow_pickle=True)
for k in gz["names"]: q = gz[k] & U; v = others(q, up, 1); G = np.where(np.isfinite(v), v, G)
np.savez_compressed(D / "breadth.npz", S=S.astype("float32"), G=G.astype("float32"), L=L)
F = {h: exc(p, np.clip(fwd(p, h), -.8, 1.5)) for h in (20, 60)}; n = 0
for nm, A in (("business group", G), ("sub-industry", S)):
    for lab, q in (("siblings up >=2/3", A >= .66), ("mixed", (A > .34) & (A < .66)), ("siblings down <=1/3", A <= .34), ("no siblings", ~np.isfinite(A))):
        o = []
        for h in (20, 60):
            m = L & q & np.isfinite(F[h]); last = np.full(N, -999); keep = np.zeros_like(m); n += 1
            for t in np.where(m.any(1))[0]: j = np.where(m[t] & (t - last >= h))[0]; keep[t, j] = True; last[j] = t
            x = F[h][keep]; y = idx.year[np.where(keep)[0]]; g = pd.Series(100 * x).groupby(np.asarray(y)).mean(); mth = pd.Series(x).groupby(np.asarray(idx.to_period("M")[np.where(keep)[0]])).mean(); o.append(f"h{h} n{keep.sum()} {100 * x.mean():+.1f}% med {100 * np.median(x):+.1f} t{mth.mean() / mth.std() * len(mth) ** .5:+.1f} yrs+ {(g > 0).sum()}/{len(g)} | -13:{100 * x[y <= 2013].mean():+.1f} 14-19:{100 * x[(y > 2013) & (y < 2020)].mean():+.1f} 20-:{100 * x[y >= 2020].mean():+.1f}")
        print(f"{nm:<15}{lab:<20}", " || ".join(o), flush=True)
log("e2_confirm", n, "strong stocks split by siblings' trend")
