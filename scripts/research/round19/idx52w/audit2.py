"""Is the leaders result a data fault? Daily jumps past the exchange limit while held, unknown opens, and the same rule on Yahoo's bars alone."""
from cache import *
P, F, S = fast(); idx = P["idx"]; ix = lambda d: idx.searchsorted(pd.Timestamp(d)); a, b = ix("2020-01-01"), len(idx)
def book(P, F, a, b, g=None, **kw):
    g = F["br"] > .4 if g is None else g; s = (F["ma50"] > F["ma200"]) & (F["Cf"] > F["ma50"]) & F["U"] & (F["rsm"] >= .9) & (F["hi"] >= .95) & g[:, None]
    return sim(P, F, s, a, b, **(dict(key=F["rsm"], N=10, eq_w=True, wmax=.1, T=None, entry="open", gate=g) | kw))
if __name__ == "__main__":
    e, T = book(P, F, a, b); r = e.pct_change(); print("merged", np.round(met(r), 2), years(r)); C = P["Cf"]; q = []
    for _, x in T.iterrows():
        j = int(x.j); z = C[int(x["in"]):int(x.out) + 1, j]; d = z[1:] / z[:-1] - 1
        for i in np.where(abs(d) > .345)[0]: q.append((F["cols"][j], str(idx[int(x["in"]) + i + 1].date()), round(100 * d[i], 1), round(float(x.pnl), 3)))
    print(len(T), "trades; daily moves over 34.5% while held:", q); T["sym"] = F["cols"][T.j]; g = T.groupby("sym").pnl.sum().sort_values(ascending=False); print("share of gain, best 10 names", round(g.head(10).sum() / g.sum(), 2), g.head(12).round(2).to_dict())
    yh = pd.read_parquet(ME.parents[1] / "round14/w1_idx_bear/cache/panel.parquet", columns=["sym"]).sym.unique(); print("trades in names Yahoo does not have", int((~T.sym.isin(yh)).sum()), "pnl", round(T.pnl[~T.sym.isin(yh)].sum(), 2), "all", round(T.pnl.sum(), 2))
    import pickle; m = load(sealed=True); pickle.dump(m, open(ME / "data/yahoo.pkl", "wb")); del m
    P2, F2, S2 = setup19("yahoo.pkl"); i2 = P2["idx"]; a2, b2 = i2.searchsorted(pd.Timestamp("2020-01-01")), len(i2); e2, T2 = book(P2, F2, a2, b2); r2 = e2.pct_change(); print("Yahoo only", np.round(met(r2), 2), years(r2)); T2["sym"] = F2["cols"][T2.j]; print(T2.groupby("sym").pnl.sum().nlargest(8).round(2).to_dict())
