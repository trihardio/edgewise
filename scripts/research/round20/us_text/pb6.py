"""Pairs inside the same risk: rank by filing score within five volatility groups, long the best, short the worst, equal names a group. No market or junk bet left."""
from pbook import *
g = pd.read_parquet(W / "grid.parquet"); FE = feemat(); fee = FE[g.t.values, g.j.values]
def grouped(g, s, share, band, side, ok, by="sd", ng=5, only=None):
    d = pd.DataFrame(dict(t=g.t.values, j=g.j.values, s=side * s, v=g[by].values)); d = d[np.isfinite(d.s) & ok]; d["b"] = np.minimum((d.groupby("t").v.rank(pct=True) * ng).astype(int), ng - 1)
    if only is not None: d = d[d.b.isin(only)]
    d["q"] = d.groupby(["t", "b"]).s.rank(pct=True, ascending=False); held = set(); S = [np.empty(0, int)] * (T + 1)
    for t, x in d.groupby("t"):
        held = set(x.j.values[x.q <= share]) | (held & set(x.j.values[x.q <= band])); a = np.fromiter(held, int, len(held))
        for u in range(t + 1, min(t + 22, T + 1)): S[u] = a
    return S
def ls(g, s, share, band, only=None, lab="", cost=1., fc=.1):
    L = run(grouped(g, s, share, band, 1, np.ones(len(g), bool), only=only), 1, cap=.05, cost=cost, hedge=0); S = run(grouped(g, s, share, band, -1, fee < fc, only=only), -1, cap=.05, fee=FE, cost=cost, hedge=0); n = min(len(L["ret"]), len(S["ret"])); r = L["ret"][-n:] + S["ret"][-n:]; t = L["t"][-n:]
    print(stats(r, t, lab)[0], f"| n {L['n'].mean():.0f}/{S['n'].mean():.0f} beta {np.cov(r, B['IWM'][t])[0, 1] / B['IWM'][t].var():.2f}", flush=True); return r, t
if __name__ == "__main__":
    for nm in ("s_cat_1", "s_gbm_forms", "s_gbm_both"):
        s = np.load(W / f"{nm}.npy")
        for sh, bd, only in ((.1, .2, None), (.05, .1, None), (.1, .2, (3, 4)), (.1, .2, (4,))): ls(g, s, sh, bd, only, f"{nm} {sh} {only}")
