"""Each market on its own fund family: fade 10/20/40-day dollar flow; real ETF, next open, costs. Alpha against holding it and against its own price trend."""
from roll import *
rows = []; keep = {}
for u in U:
    for n in (5, 10, 20, 40):
        s = -zz(P["flow"][[u]].rolling(n, min_periods=max(1, n // 2)).sum()[u] / G[u].shift(n)); size = (.10 / 252 ** .5 / vol[u]).clip(upper=1.0) if u in ("GAS", "VIX", "OIL", "SLV") else 1.0
        w = pd.DataFrame({u: (s.clip(-1, 1) * size).rolling(5, min_periods=1).mean()}).fillna(0); r_, t_ = pnl(w, 5e-4); r_ = r_["2008":"2026-12-18"]; r_ = r_[(w[u].reindex(r_.index) != 0).cummax()]
        mom = pnl(pd.DataFrame({u: (zz(O[u].pct_change(n, fill_method=None) / vol[u]).clip(-1, 1) * size).rolling(5, min_periods=1).mean()}).fillna(0))[0]; X = pd.concat([oo[u] * (size if np.isscalar(size) else size), mom], axis=1); keep[u, n] = r_
        rows.append((u, n, st(r_[:"2016"])["sharpe"] if len(r_[:"2016"]) > 200 else np.nan, st(r_["2017":])["sharpe"], st(r_)["cagr"], st(r_)["dd"], *nw(r_, X)[:2]))
t = pd.DataFrame(rows, columns="u n sh1 sh2 cagr dd alpha t".split()); t.to_csv(D / "own.csv", index=False); pd.to_pickle(keep, D / "own.pkl")
q = t.groupby("u")[["sh1", "sh2", "cagr", "dd", "alpha", "t"]].mean().round(2); q["pos4"] = t.assign(k=(t.sh1 > 0) & (t.sh2 > 0)).groupby("u").k.sum(); print(q.sort_values("t").to_string())
