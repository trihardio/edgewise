"""Is the Chinese data right (against the same goods in the West, by year)? And does China lead the West?"""
from west2 import *
import china as Z
T = dict(CU="COPPER", AU="GOLD", AG="SILVER", SC="CRUDE_W", FU="HEATOIL", SR="SUGAR11", CF="COTTON2", M="SOYMEAL", Y="SOYOIL", A="SOYBEAN", C="CORN", LH="LEANHOG")
if __name__ == "__main__":
    w, B, r, cost = pd.read_pickle(D / "west3.pkl"); z_ = Z.cn_panel(); cr = z_["r"].reindex(r.index); wk = lambda y: (1 + y.fillna(0)).resample("W-WED").prod() - 1
    print("weekly correlation of the same goods, 2019 to 2026"); G, R = wk(cr["2019":]), wk(r["2019":])
    for a, b in T.items(): print(f"  {a:3s} {b:9s}", *[f"{g.iloc[:, 0].corr(g.iloc[:, 1]):.2f}" for _, g in pd.concat([G[a], R[b]], axis=1).groupby(G.index.year)])
    k = z_["k"]; print("curve known, share of tradable days by year", k.notna().where(z_["ok"]).stack().groupby(level=0).mean().groupby(k.index.year).mean().round(2).to_dict())
    pr = pd.DataFrame({b: cr[a] - r[b] for a, b in T.items() if b not in ("LEANHOG",)}); own_ = pd.DataFrame({b: cr[a] for a, b in T.items() if b != "LEANHOG"}); P = {}; print("== does China lead? 2019 on")
    for n in (1, 5, 21, 63): one(P, "China leads", f"dearer in China than here {n}", z(pr.rolling(n, min_periods=max(1, n * 3 // 4)).sum(), 250), r, cost); one(P, "China leads", f"China's own move {n}", z(own_.rolling(n, min_periods=max(1, n * 3 // 4)).sum(), 250), r, cost)
    zk = pd.DataFrame({b: k[a].reindex(r.index) for a, b in T.items() if b != "LEANHOG"}); one(P, "China leads", "Chinese curve tight", (zk / vol(r)[zk.columns] * 2).clip(-2, 2), r, cost); one(P, "China leads", "Chinese curve against its own year", z(zk.rolling(5).mean() - zk.rolling(250, min_periods=150).mean(), 250), r, cost)
