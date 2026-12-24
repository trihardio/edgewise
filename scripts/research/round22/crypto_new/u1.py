"""The American crowd by coin: Coinbase's share of volume, its change, and the Coinbase price gap to Binance."""
from base import *
P = Pan("2020-06-01"); fr = {}; cl = {}
for c in set(P.coin):
    for d in (D / "cb", RS / "round19/trend/data/cb"):
        f = d / f"{c}.parquet"
        if f.exists():
            x = pd.read_parquet(f)
            if not len(x): break
            t = pd.to_datetime(x["ts"], unit="s") if "ts" in x else pd.DatetimeIndex(pd.to_datetime(x.index)).tz_localize(None); x.index = pd.DatetimeIndex(t).normalize(); x = x[~x.index.duplicated()].sort_index().astype({"close": float, "vol": float}); fr[c], cl[c] = x.close * x.vol, x.close; break
q, c = pd.DataFrame(fr), pd.DataFrame(cl); q, c = q[q.index >= "2020-06-01"], c[c.index >= "2020-06-01"]; b = pd.DataFrame(P.qv, P.idx, P.coin); b = b.loc[:, ~b.columns.duplicated()].reindex(index=q.index, columns=q.columns); pb = pd.DataFrame(P.c, P.idx, P.coin); pb = pb.loc[:, ~pb.columns.duplicated()].reindex(index=c.index, columns=c.columns)
mult = (pb / c).median(); pb = pb / 10 ** np.round(np.log10(mult)); gap = np.log(c / pb).where(lambda v: v.abs() < .2); print("coins", q.shape[1], {y: int(g.notna().any().sum()) for y, g in q.groupby(q.index.year)}); F = {}
sm = lambda x, n: x.rolling(n, min_periods=max(2, n // 2)).sum(); lg = lambda x: np.log(x.where(x > 0))
F["share30"] = P.fact(lg(sm(q, 30)) - lg(sm(b, 30))); F["share7"] = P.fact(lg(sm(q, 7)) - lg(sm(b, 7)))
for a, z in ((3, 30), (7, 30), (7, 90), (30, 90)): F[f"share_chg{a}_{z}"] = P.fact((lg(sm(q, a)) - lg(sm(b, a))) - (lg(sm(q, z)) - lg(sm(b, z)))); F[f"usvol_chg{a}_{z}"] = P.fact(lg(sm(q, a)) - lg(sm(q, z)))
for n in (3, 7, 30): F[f"gap{n}"] = P.fact(gap.rolling(n, min_periods=2).mean())
F["gap_chg7_30"] = P.fact(gap.rolling(7, min_periods=3).mean() - gap.rolling(30, min_periods=10).mean())
U = {"100": P.uni(100), "150nm": P.uni(150, memes=False)}; o = sweep(P, "coinbase_crowd", F, U, Hs=(3, 7, 14, 28), a="2020-10-01")
for k in ("share30|100|fifth|14", "share_chg7_30|100|fifth|7", "gap7|100|fifth|7", "gap30|100|fifth|14"): y = o[k]; print(k, {int(a): round(float(st(g)["sh"]), 1) for a, g in y.groupby(y.index.year)})
