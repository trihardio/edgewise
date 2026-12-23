"""Machine check: does a ridge model (features, squares and products with price speed) that sees each coin's chain figures pick coins better than one that sees only price and volume? Trained each January on earlier years, 7-day gap, target = 7-day return rank."""
import numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
import pyarrow.parquet as pq
from lib import st, yr, log, ex_best
from coins import spot, rets, chain, L, T
have = set(pq.ParquetFile(T / "spotx_close.parquet").schema_arrow.names); F = chain(have); U = sorted(F); o, c, q = spot(U); r = rets(o, c); liq = q.rolling(30, min_periods=20).median().shift(1); live = (liq > 5e5) & r.notna() & (c.rolling(60).count().shift(1) >= 55)
g = lambda m: pd.DataFrame({k: f[m].where(f[m] > 0) for k, f in F.items() if m in f and f[m].notna().sum() > 300}).reindex(index=c.index, columns=U)  # noqa: E731
x = lambda z, a, b: L(z.rolling(a, min_periods=a * 2 // 3).mean() / z.rolling(b, min_periods=b * 2 // 3).mean())  # noqa: E731
P, C, lc = {}, {}, L(c); v = lc.diff()
for n in (1, 3, 7, 14, 30, 90, 180): P[f"r{n}"] = lc.diff(n)
for n in (7, 30, 90): P[f"v{n}"] = v.rolling(n).std()
P["dd90"] = lc - lc.rolling(90, min_periods=60).max(); P["qv_x"] = x(q, 7, 90); P["qv_x2"] = x(q, 3, 30); P["liq"] = L(liq.shift(-1))
for m, n in (("TxCnt", "tx"), ("AdrActCnt", "adr"), ("TxTfrCnt", "tfr"), ("FeeTotNtv", "fee")):
    z = g(m)
    for a, b in ((1, 30), (7, 30), (7, 90), (30, 90), (30, 365)): C[f"{n}_{a}_{b}"] = x(z, a, b)
nb, mc, mv, ad = g("AdrBalCnt"), g("CapMrktCurUSD"), g("CapMVRVCur"), g("AdrActCnt"); C["nb30"] = L(nb).diff(30); C["nb7"] = L(nb).diff(7); C["mvrv"] = L(mv); C["mvrv_x"] = x(mv, 1, 90); C["real30"] = L(mc / mv).diff(30); C["real7"] = L(mc / mv).diff(7); C["turn"] = L(ad.rolling(7).mean() / nb); C["cap_adr"] = L(mc / ad.rolling(30).mean()); C["nvt"] = L(mc / g("TxTfrCnt").rolling(30).mean()); C["iss"] = L(g("SplyCur")).diff(30)
rk = lambda z: (z.where(live.shift(-1).fillna(False)).rank(axis=1, pct=True) - .5)  # noqa: E731
A = {k: rk(z).shift(1) for k, z in P.items()}; A.update({k: rk(z).shift(2) for k, z in C.items()}); fut = (o.shift(-7) / o - 1); y = fut.where(live).rank(axis=1, pct=True) - .5; idx = c.index[c.index >= "2018-01-01"]
M = pd.concat({k: z.reindex(idx).stack(future_stack=True).astype("float32") for k, z in A.items()}, axis=1); Y = y.reindex(idx).stack(future_stack=True).astype("float32"); ok = live.reindex(idx).stack(future_stack=True).astype(bool); day = M.index.get_level_values(0); print("coins", len(U), "rows", int(ok.sum()))
def book(s, hold=7, fr=1 / 3, cost=.002):
    k = s.where(live).rank(axis=1, pct=True); n = s.where(live).notna().sum(axis=1); hi, lo = (k > 1 - fr) * 1., (k <= fr) * 1.; w = hi.div(hi.sum(axis=1), axis=0).fillna(0); z = lo.div(lo.sum(axis=1), axis=0).fillna(0); w[n < 9] = 0; z[n < 9] = 0; w, z = w.rolling(hold).mean().fillna(0), z.rolling(hold).mean().fillna(0)
    return ((w - z) * r.fillna(0)).sum(axis=1) / 2 - cost * (w.diff().abs() + z.diff().abs()).sum(axis=1) / 2
rows, imp = [], None
for lab, cols in (("price", list(P)), ("chain", list(C)), ("both", list(P) + list(C))):
    out = []
    for Yr in range(2020, 2027):
        tr = ok & Y.notna() & (day < pd.Timestamp(f"{Yr}-01-01") - pd.Timedelta("8D")); te = ok & (day.year == Yr); s = 0
        g_ = lambda q: np.c_[(z := M.loc[q, cols].fillna(0).to_numpy(np.float32)), z ** 2 - 1 / 12, z * z[:, [0]], z * z[:, [min(4, z.shape[1] - 1)]]]  # noqa: E731
        A_, B_ = g_(tr), g_(te); s = B_ @ np.linalg.solve(A_.T @ A_ + 300 * np.eye(A_.shape[1]), A_.T @ Y[tr].to_numpy())
        out.append(pd.Series(s, M.index[te])); pass
    s = pd.concat(out).unstack().reindex(index=c.index, columns=U); ic = s.corrwith(y, axis=1).dropna(); z = book(s)["2020":]; rows.append(dict(name=f"tree {lab}", **st(z), note=yr(z))); print(lab, "rank corr %.3f t(7d) %.1f" % (ic.mean(), ic.mean() / ic.std() * (len(ic) / 7) ** .5), st(z), yr(z), "ex best", ex_best(z)); z.to_frame("ret").to_parquet(f"{__file__.rsplit('/', 1)[0]}/data/ml_{lab}.parquet")
log("tree picks", rows)
