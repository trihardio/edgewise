"""Named groups: group momentum, laggards after a leader's jump, group breakouts. Excess return over liquid stocks of the same day."""
from ln import *
from groups import table
p = load("2005-01-01", ("O", "Cf", "U", "v20", "tr", "R", "H", "X")); idx, pos, U = p["idx"], p["pos"], p["U"]; T, N = U.shape
g = table(); g = g[g.code.isin(pos)]; names = list(g.g.unique()); M = {k: np.zeros((T, N), bool) for k in names}
for r in g.itertuples(): M[r.g][idx.searchsorted(r.a):idx.searchsorted(r.b), pos[r.code]] = True
C = p["Cf"]; lg = np.log(C); mv = lambda n: np.vstack([np.full((n, N), np.nan), lg[n:] - lg[:-n]]); m = {n: mv(n) for n in (1, 5, 20, 60, 120)}; mk = {n: np.nanmedian(np.where(U, m[n], np.nan), 1) for n in m}
liq = U; np.savez_compressed(D / "gmask.npz", names=np.array(names), **M)
GM = {n: np.full((T, len(names)), np.nan) for n in m}; sz = np.zeros((T, len(names)), int)
for k, nm in enumerate(names):
    q = M[nm] & liq; sz[:, k] = q.sum(1)
    for n in m: GM[n][:, k] = np.where(sz[:, k] >= 2, np.nanmean(np.where(q, m[n], np.nan), 1), np.nan)
F = {h: exc(p, np.clip(fwd(p, h), -.7, 1.5)) for h in (5, 10, 20, 60)}
def ev(nm, S, hs=(5, 10, 20, 60)):
    out = []
    for h in hs:
        s = S & U & np.isfinite(F[h]); 
        # one event a stock per h sessions
        last = np.full(N, -999); keep = np.zeros_like(s)
        for t in np.where(s.any(1))[0]:
            j = np.where(s[t] & (t - last >= h))[0]; keep[t, j] = True; last[j] = t
        d = np.where(keep.any(1))[0]; v = np.array([np.nanmean(F[h][t, keep[t]]) for t in d]); x = F[h][keep]; yr = pd.Series(100 * x, idx.year[np.where(keep)[0]]).groupby(level=0).mean()
        out.append(f"h{h}: n{keep.sum()} d{len(d)} {100 * x.mean():+.1f}% med {100 * np.median(x):+.1f} t{v.mean() / v.std() * len(v) ** .5:+.1f} yrs+ {(yr > 0).sum()}/{len(yr)}")
    print(f"{nm:<34}", " | ".join(out), flush=True)
def big(k): return M[names[k]] & liq
n = 0
for w in (5, 20, 60, 120):                                             # strongest groups: hold all members, the leader only, the laggard only
    rk = pd.DataFrame(np.where(sz >= 2, GM[w], np.nan)).rank(axis=1, pct=True).to_numpy(); A = np.zeros((T, N), bool); Ld = A.copy(); Lg = A.copy()
    for k in range(len(names)):
        t = np.where((rk[:, k] > .9) & (GM[w][:, k] > 0))[0]; q = big(k)
        A[t] |= q[t]; z = np.where(q, m[w], np.nan); hi = np.nanmax(z[t], 1); lo = np.nanmin(z[t], 1); Ld[t] |= (z[t] == hi[:, None]); Lg[t] |= (z[t] == lo[:, None])
    ev(f"top10% groups mom{w} all", A); ev(f"  its strongest member", Ld); ev(f"  its weakest member", Lg); n += 12
ex1 = np.nan_to_num(m[1] - mk[1][:, None]); ex5 = np.nan_to_num(m[5] - mk[5][:, None]); v = np.nan_to_num(p["v20"])
for thr, w, X_ in ((.07, 1, ex1), (.12, 1, ex1), (.15, 5, ex5), (.25, 5, ex5)):   # a jump of the group's most traded member; siblings that did not move
    S1 = np.zeros((T, N), bool); S2 = S1.copy(); J = S1.copy()
    for k in range(len(names)):
        q = big(k); vv = np.where(q, v, -1); ld = vv.argmax(1); t = np.where((sz[:, k] >= 2) & (X_[np.arange(T), ld] > thr))[0]
        for i in t:
            o = q[i].copy(); o[ld[i]] = False; S1[i] |= o & (X_[i] < thr / 4); S2[i] |= o & (X_[i] >= thr / 4); J[i, ld[i]] = True
    ev(f"leader +{thr:.0%} in {w}d: still siblings", S1); ev("  moving siblings", S2); ev("  the leader itself", J); n += 12
log("a2_groups", n, "named groups event map")
