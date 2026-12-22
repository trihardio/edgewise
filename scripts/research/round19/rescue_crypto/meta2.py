"""Same rolling choice, but on families (one idea averaged over timeframes and holding times) so a lucky cell cannot win."""
from meta import *
from meta import A, days, yr
X, nm = build(); X2, _ = build(2.0)
P = pd.DataFrame([n.split("|") for n in nm], columns="rule tier hold ver".split()); P["idea"] = P.rule.str.split(":").str[1]
P["scale"] = np.where(P.ver.isin(["LH", "SH"]), .5, 1.)
TREND = {"donch20_S", "supert_S", "pull_S", "macd_S", "rsi2_S", "retest_S", "squeeze_S", "ict_S", "rallyfade_S", "lo24_S", "volspike_S", "vwap_S", "swp48_S", "pump_S", "blowoff_S"}
for lab, by in (("idea x tier x version", ["idea", "tier", "ver"]), ("idea x tier x version x hold", ["idea", "tier", "ver", "hold"])):
    g = P.groupby(by).indices; K = list(g)
    Y = np.stack([(X[i] * P.scale.to_numpy()[i, None]).mean(0) for i in g.values()]); Y2 = np.stack([(X2[i] * P.scale.to_numpy()[i, None]).mean(0) for i in g.values()])
    print("==", lab, len(K)); rows = []
    for k in (1, 3, 5, 10):
        r, r2, pk = np.zeros(len(days)), np.zeros(len(days)), []
        for y in range(2022, 2027):
            tr, te = yr < y, yr == y; s = np.where((np.abs(Y[:, tr]) > 0).mean(1) > .3, sr(Y[:, tr]), -9)
            p = np.argsort(-s)[:k]; pk.append("/".join("|".join(K[p[0]])  for _ in (0,)))
            w = 1 / (Y[p][:, tr].std(1) + 1e-9); w /= w.sum(); r[te], r2[te] = w @ Y[p][:, te], w @ Y2[p][:, te]
        m = yr >= 2022; rows.append(dict(k=k, **stats(r[m], days[m]), sr2=sr(r2[m]), first=pk))
    t = pd.DataFrame(rows); print(t.drop(columns="first").round(2).to_string(index=False)); print(t["first"][0])
