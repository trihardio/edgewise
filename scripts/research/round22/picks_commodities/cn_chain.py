"""China, chosen elsewhere: each January the ranked versions are chosen on WESTERN data of earlier years only and traded in China for the year. Beside it: no choice at all, China's own past, and luck."""
from cn_test import *
FAMS = ("carry", "trend", "front against next", "skew", "calm", "reversal", "value", "season")
def cn_scale(W, z, target=.10, cap=1.):
    y = Z.cn_run(W, z, 0); v = (y.rolling(60, min_periods=30).std() * np.sqrt(244)).clip(lower=.01); q = W.mul((target / v).clip(upper=8), axis=0); g = q.abs().sum(axis=1); return q.mul((cap / g).clip(upper=1).where(g > 0, 0), axis=0)
def west_scores(P, yr, kind="all"):
    """Sharpe at twice the costs since the start, versions that China can also have, data to 28 December of the year before."""
    sc = {}
    for k, (W, y, y2) in P.items():
        a, b = k.split("|", 1)
        if a != kind or b.split("|")[0] not in FAMS: continue
        t = live(y2)[:f"{yr - 1}-12-28"]; t = t[:"2024-03-28"]                      # Western curve facts end with the real contracts
        if len(t) > 1000: sc[b] = sr(t)
    return sc
def follow(CP, picks, kind="all"):
    ix = next(iter(CP.values()))[0].index; cols = next(iter(CP.values()))[0].columns; O = pd.DataFrame(0., ix, cols)
    for yr, ks in picks.items():
        ks = [k for k in ks if f"{kind}|{k}" in CP]
        for k in ks: W = CP[f"{kind}|{k}"][0].loc[str(yr)]; O.loc[W.index] += W.to_numpy() / len(ks)
    return O.rolling(5, min_periods=1).mean()                                      # a changed choice is phased in over a week
def rep(nm, W, z, **a):
    q = cn_scale(W, z, **a); y, y2 = live(Z.cn_run(q, z, 1)), Z.cn_run(q, z, 2); y2 = y2[y.index[0]:]; cn_line(nm, y, y2, q); log("china chain", nm, y, y2)
    b = y.groupby(y.index.year).sum().idxmax(); print("    ", {k: float(v) for k, v in stat(y).items()}, "no best year", round(sr(y[y.index.year != b]), 2), "gross", round(float(q[y.index[0]:].abs().sum(axis=1).mean()), 2), yearly(y)); return q, y, y2
if __name__ == "__main__":
    z = Z.cn_panel(); P = pd.read_pickle(D / "pool.pkl"); CP = pd.read_pickle(D / "cn_pool.pkl"); YR = range(2019, 2027); out = {}; print("products", z["r"].shape[1], "last day", z["r"].index[-1])
    for kind in ("all", "group", "own"):
        S = {yr: west_scores(P, yr, kind) if kind != "own" else {k.split("|", 1)[1]: sr(live(y2)[:f"{yr - 1}-12-28"][:"2024-03-28"]) for k, (W, y, y2) in P.items() if k.startswith("own|") and "stocks" not in k} for yr in YR}
        for nm, sh in (("best third", 1/3), ("best tenth", .1), ("all of them", 1.)):
            pk = {yr: [k for k in sorted(s, key=s.get, reverse=True)][:max(1, int(np.ceil(len(s) * sh)))] for yr, s in S.items()}; W = follow(CP, pk, kind); out[kind, nm] = rep(f"{kind}: West's {nm}, traded in China", W, z)
            if kind == "all" and sh < 1: print("     2019:", pk[2019][:8], "2026:", pk[2026][:8])
        fb = {yr: [k for f in FAMS for k in sorted([q for q in s if q.split("|")[0] == f], key=s.get, reverse=True)[:1] if s[k] > 0] for yr, s in S.items()}
        if kind != "own": W = follow(CP, fb, kind); out[kind, "one a family"] = rep(f"{kind}: West's best of each family", W, z); print("     2026:", fb[2026])
    print("== target risk without the 1x cap"); W = follow(CP, {yr: sorted(west_scores(P, yr), key=west_scores(P, yr).get, reverse=True)[:12] for yr in YR}); rep("all, best 12, 10% risk, cap 4x", W, z, cap=4.); rep("all, best 12, 20% risk, cap 8x", W, z, target=.2, cap=8.)
    pd.to_pickle(out, D / "cn_chain.pkl")
    print("== luck: the chosen signals dealt to the wrong products, 200 times; signals shifted in time, 100 times"); q, y, _ = out["all", "best third"]; rng = np.random.default_rng(1); a = []; b = []
    for i in range(200):
        W2 = q.copy(); p = rng.permutation(q.shape[1]); W2 = W2.iloc[:, p].set_axis(q.columns, axis=1).where(z["ok"].reindex(q.index)[q.columns], 0); a.append(sr(live(Z.cn_run(W2, z, 1))))
    for i in range(100):
        n = int(rng.integers(120, 900)); W2 = q.shift(n).fillna(0).where(z["ok"].reindex(q.index)[q.columns], 0); b.append(sr(Z.cn_run(W2, z, 1).iloc[n + 20:]))
    print("real", round(sr(y), 2), "wrong products 5/50/95/max", np.round(np.percentile(a, [5, 50, 95, 100]), 2), "shifted", np.round(np.percentile(b, [5, 50, 95, 100]), 2))
    H = (z["ok"].reindex(q.index)[q.columns] / vol(z["r"]).reindex(q.index)[q.columns]).fillna(0); rep("just hold everything, equal risk", H * .01, z)
