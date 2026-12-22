"""Term structure and skew as signals (REAL trades): mean weekly-entry P&L (% of spot) by tercile of the signal, terciles from the trailing 365 days."""
from simple import *
O = []
for c in ("BTC", "ETH"):
    C = coin(c); o = pd.read_parquet(H / f"data/smile_{c}.parquet"); e = o[o.kind == "e"].copy()
    def at(g, T, col): g = g.sort_values("tau"); return np.interp(T, g.tau, g[col]) if len(g) > 1 else np.nan
    F = pd.DataFrame({d: dict(slope=at(g, 7, "a") / at(g, 35, "a"), skew=at(g, 14, "b") / at(g, 14, "a"), wing=at(g, 14, "cc") / at(g, 14, "a"), iv7=at(g, 7, "a") * 100) for d, g in e.groupby("day")}).T
    F["vrp7"] = F.iv7 - pd.Series(SG[c].rv7.to_numpy(), range(len(C.ix))).reindex(F.index); F["pct"] = P(SG[c]).to_numpy()[F.index.astype(int)]
    for s in ("slope", "skew", "wing", "vrp7"):
        q = F[s].shift(1).rolling(52, min_periods=20).quantile(.33), F[s].shift(1).rolling(52, min_periods=20).quantile(.67); F[s + "_t"] = np.where(F[s] < q[0], 0, np.where(F[s] > q[1], 2, 1)); F.loc[q[0].isna(), s + "_t"] = np.nan
    for k, T, tol, h in (("STD", 7, 0, 0), ("STD", 7, 0, 1), ("STD", 28, 7, 0), ("C25", 14, 0, 0), ("P25", 14, 0, 0), ("RR25", 14, 0, 0), ("P10", 28, 7, 0), ("C10", 28, 7, 0)):
        for i in F.index.astype(int):
            n = pick(c, i, T, tol); x = tpath(c, i, n, STR[k], None, bool(h)) if n else None
            if x is not None: O.append((c, C.ix[i].year, k + ("h" if h else ""), T, x.sum() * 100, *F.loc[i, ["slope_t", "skew_t", "wing_t", "vrp7_t", "pct"]]))
O = pd.DataFrame(O, columns="c y k T pnl slope skew wing vrp7 pct".split()); g = O.groupby(["k", "T"]).pnl; print("all  mean", (g.mean()).round(2).to_dict())
for s in ("slope", "skew", "wing", "vrp7"):
    T = O.pivot_table(index=["k", "T"], columns=s, values="pnl").round(2); D = O[O[s].isin([0, 2])]; e = D.assign(per=np.where(D.y <= 2022, "to22", "from23")).pivot_table(index=["k", "T"], columns=["per", s], values="pnl"); T["hi-lo to22"] = e["to22"][2] - e["to22"][0]; T["hi-lo 23on"] = e["from23"][2] - e["from23"][0]; print(s); print(T.round(2).to_string())
print("tail: always buy", {k: O[O.k == k].groupby("y").pnl.mean().round(2).to_dict() for k in ("P10", "C10")})
