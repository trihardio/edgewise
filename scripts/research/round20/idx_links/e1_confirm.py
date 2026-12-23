"""Inside a list of strong stocks near their year high (the kind round 19's Leaders book holds): do links to peers, group, industry and commodity separate the good ones?"""
from ln import *
p = load("2005-01-01", ("O", "Cf", "U", "v20", "sec", "X", "br")); idx, U = p["idx"], p["U"]; T, N = U.shape; C = pd.DataFrame(p["Cf"]); lg = np.log(p["Cf"]); mv = {n: np.vstack([np.full((n, N), np.nan, "float32"), lg[n:] - lg[:-n]]) for n in (5, 20, 60, 120)}
r = C.pct_change().clip(-.35, .35); v250 = r.rolling(250, min_periods=200).std().to_numpy(); sm = np.where(U, (C / C.shift(252) - 1).to_numpy() / v250, np.nan); hi = (C / C.rolling(250, min_periods=200).max()).to_numpy(); m50, m200 = C.rolling(50, min_periods=45).mean().to_numpy(), C.rolling(200, min_periods=180).mean().to_numpy()
rk = pd.DataFrame(sm).rank(axis=1, pct=True).to_numpy(); L = U & (rk > .8) & (hi > .93) & (p["Cf"] > m50) & (m50 > m200) & (mv[5] < .2) & (p["br"] > .4)[:, None]; print("list a day", L.sum(1)[L.any(1)].mean().round(1))
z = np.load(D / "peers.npz"); F = {f"peer{n}": z[f"p10_{n}"] for n in (5, 20, 60)}; F["gap20"] = F["peer20"] - mv[20]; F["gap60"] = F["peer60"] - mv[60]
def grp(lab, A, minn=3):
    out = np.full((T, N), np.nan, "float32")
    for g in np.unique(lab):
        if g in ("", "?"): continue
        q = (lab == g); u = U & q; s = np.nansum(np.where(u, A, 0), 1)[:, None]; n = (u & np.isfinite(A)).sum(1)[:, None]; oth = (s - np.where(u, np.nan_to_num(A), 0)) / np.maximum(n - u, 1); out[:, q] = np.where(n - u >= minn - 1, oth, np.nan)[:, q]      # the others in the group, not the stock itself
    return out
sub = p["sec"]; big = np.array([s[:1] for s in sub]); up = (p["Cf"] > m50).astype("float32"); up[~np.isfinite(m50)] = np.nan
F["sub_mom20"] = grp(sub, mv[20]); F["sub_mom60"] = grp(sub, mv[60]); F["sub_breadth"] = grp(sub, up); F["sec_breadth"] = grp(big, up); F["sec_mom60"] = grp(big, mv[60])
gz = np.load(D / "gmask.npz", allow_pickle=True); gm = np.full((T, N), np.nan, "float32"); gb = gm.copy()
for k in gz["names"]:
    q = gz[k] & U; n = q.sum(1)[:, None]; s = np.nansum(np.where(q, mv[60], 0), 1)[:, None]; s2 = np.nansum(np.where(q, np.nan_to_num(up), 0), 1)[:, None]; gm = np.where(q & (n >= 3), (s - np.nan_to_num(mv[60])) / np.maximum(n - 1, 1), gm); gb = np.where(q & (n >= 3), (s2 - np.nan_to_num(up)) / np.maximum(n - 1, 1), gb)
F["group_mom60"] = gm; F["group_breadth"] = gb; np.savez_compressed(D / "linkf.npz", **{k: v.astype("float32") for k, v in F.items()})
Y = {h: exc(p, np.clip(fwd(p, h), -.8, 1.5)) for h in (20, 60)}; n = 0
for k, A in F.items():
    o = []
    for h in (20, 60):
        d = np.zeros(T, bool); d[::h] = True; q = L & np.isfinite(A) & np.isfinite(Y[h]) & d[:, None]; ii, jj = np.where(q); a, y = A[q], Y[h][q]; x = pd.DataFrame(dict(t=ii, a=a, y=y)); x["r"] = x.groupby("t").a.rank(pct=True); c = x.groupby("t").t.transform("size"); x = x[c >= 6]; n += 1
        hi_, lo_ = x[x.r > 2 / 3].groupby("t").y.mean(), x[x.r <= 1 / 3].groupby("t").y.mean(); df = (hi_ - lo_).dropna(); yr = df.groupby(idx.year[df.index]).mean(); o.append(f"h{h}: hi {100 * hi_.mean():+.1f} lo {100 * lo_.mean():+.1f} diff t {df.mean() / df.std() * len(df) ** .5:+.1f} yrs+ {(yr > 0).sum()}/{len(yr)} 06-13 {100 * df[idx.year[df.index] <= 2013].mean():+.1f} 14-19 {100 * df[(idx.year[df.index] > 2013) & (idx.year[df.index] < 2020)].mean():+.1f} 20-26 {100 * df[idx.year[df.index] >= 2020].mean():+.1f}")
    print(f"{k:<14}", " | ".join(o), flush=True)
log("e1_confirm", n, "link features inside the strong-stock list")
