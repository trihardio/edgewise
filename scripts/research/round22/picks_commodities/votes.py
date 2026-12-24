"""Do picks get better when more families of facts agree? And what size does to the books."""
from picks import *
def votes(nm, S, r, cost, holds=(20, 60), start=None, one_a_month=True):
    """S: family -> signed score table. Share of the active families on the same side, then what followed (entry next close)."""
    ks = list(S); ix = S[ks[0]].index; A = np.stack([np.sign(S[k].fillna(0).to_numpy()) for k in ks]); act = (A != 0).sum(axis=0); net = A.sum(axis=0); cr = (1 + r.reindex(ix)[S[ks[0]].columns].fillna(0)).cumprod(); c = cost.reindex(ix)[S[ks[0]].columns].to_numpy(); v = (vol(r).reindex(ix)[S[ks[0]].columns] / ANN).to_numpy(); mo = pd.Series(range(len(ix)), ix).groupby(ix.to_period("M")).last().to_numpy()
    for h in holds:
        f = ((cr.shift(-h - 1) / cr.shift(-1) - 1) * 1.).to_numpy(); rows = []
        for t in mo:
            if start and ix[t] < pd.Timestamp(start): continue
            for j in np.flatnonzero((act[t] >= 3) & (net[t] != 0) & np.isfinite(f[t])): s = np.sign(net[t, j]); rows.append((ix[t], abs(net[t, j]), act[t, j], s, s * f[t, j] - 2 * c[t, j], v[t, j] * np.sqrt(h)))
        x = pd.DataFrame(rows, columns="d net act side ret risk".split()); x["share"] = x.net / x.act; x["R"] = x.ret / x.risk
        for lab, q in (("a bare majority", x.share <= .34), ("two to one", (x.share > .34) & (x.share <= .67)), ("nearly all agree", x.share > .67), ("nearly all agree, buys", (x.share > .67) & (x.side > 0)), ("nearly all agree, sells", (x.share > .67) & (x.side < 0))):
            y = x[q]; m = y.groupby("d").R.mean(); 
            if len(y) > 50: print(f"{nm} {h} days, {lab:24s} n {len(y):5d} right {100 * (y.ret > 0).mean():.0f}% avg {100 * y.ret.mean():+.2f}% win {100 * y.ret[y.ret > 0].mean():+.1f}% loss {100 * y.ret[y.ret <= 0].mean():+.1f}% in swings {y.R.mean():+.3f} t {m.mean() / m.std() * np.sqrt(len(m) * min(1, 21 / h)):.1f}", flush=True)
def ruin(y, yrs=5, n=2000, block=21):
    rng = np.random.default_rng(0); y = y.to_numpy(); m = int(yrs * 252 / block); s = rng.integers(0, len(y) - block, (n, m)); p = np.stack([np.concatenate([y[a:a + block] for a in q]) for q in s]); e = np.cumprod(1 + p, axis=1); return 100 * float((e.min(axis=1) < .5).mean())
if __name__ == "__main__":
    from final import show, green
    w, B, r, cost = pd.read_pickle(D / "west3.pkl"); 
    for nm, st in (("West 1995 on", "1995"), ("West 2010 on", "2010"), ("West Apr 2024 on", "2024-04")): votes(nm, B, r, cost[0], start=st)
    z = Z.cn_panel(); P = pd.read_pickle(D / "pool.pkl"); CP = pd.read_pickle(D / "cn_pool.pkl"); S = {}
    for f in FAMS:
        W = follow(CP, {yr: [k for k in sorted([q for q in west_scores(P, yr) if q.split("|")[0] == f], key=west_scores(P, yr).get, reverse=True)[:3]] for yr in range(2019, 2027)}); S[f] = W
    S = {k: a for k, a in S.items() if k in ("carry", "trend", "front against next", "value")}; so = {yr: {k.split("|", 1)[1]: sr(live(y2)[:f"{yr - 1}-12-28"]) for k, (W, y, y2) in P.items() if k.startswith("own|") and "stocks" not in k} for yr in range(2019, 2027)}; S["own trend"] = follow(CP, {yr: sorted(s, key=s.get, reverse=True)[:5] for yr, s in so.items()}, "own"); votes("China", S, z["r"], z["cost"], start="2019-06")
    print("== size"); base = sum(B.values()) / 1.; q0 = w
    from west3 import mix
    M = sum(B.values()).div(sum((b.abs().sum(axis=1).rolling(20, min_periods=1).max() > 0).astype(float) for b in B.values()).replace(0, np.nan), axis=0).fillna(0)
    for t, c in ((.10, 1), (.10, 3), (.15, 3), (.20, 5)): q = scale(M, r, cost, target=t, cap=c); y = live(run(q, r, cost, 1)); show(f"West, aim {100 * t:.0f}% risk, at most {c}x", y); print("    lose half within 5 years:", round(ruin(y), 1), "% of resampled paths; average size", round(float(q[y.index[0]:].abs().sum(axis=1).mean()), 2), yearly(y["2015":]))
    print("live markets by year", {y: int(g.abs().gt(0).any().sum()) for y, g in w.groupby(w.index.year) if y >= 1995})
