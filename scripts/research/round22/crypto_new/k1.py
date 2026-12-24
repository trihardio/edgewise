"""Kraken Futures by coin, daily since March 2022: forced volume signed by the day's move, taker flow, head counts."""
from base import *
P = Pan("2022-03-25"); fr = []
for f in sorted((D / "kr").glob("*.parquet")):
    x = pd.read_parquet(f); x["coin"] = f.stem; x.index.name = "t"; fr.append(x.reset_index())
x = pd.concat(fr); x = x[x.t < "2026-12-24"]; pv = lambda c: x.pivot_table(index="t", columns="coin", values=c, aggfunc="last").astype(float)
q, ag, v, oi, nl, ns = (pv(c) for c in ("liq", "agg", "vol", "oi", "nl", "ns"))
print("coins", v.shape[1], "alive (volume in the year)", {y: int((g > 0).any().sum()) for y, g in v.groupby(v.index.year)}, "zero-volume coin days", round(float((v == 0).sum().sum() / v.notna().sum().sum()), 2))
c = pd.DataFrame(P.c, P.idx, P.coin); c = c.loc[:, ~c.columns.duplicated()]; r = c.pct_change(fill_method=None).reindex(index=v.index, columns=v.columns)
usd = (v * c.reindex(index=v.index, columns=v.columns)); print("median daily Kraken volume of a coin, $", usd.median(axis=1).resample("YE").median().round(0).to_dict())
sq = -q * np.sign(r); F = {}
for n in (3, 7, 14, 30):
    V = v.rolling(n, min_periods=n // 2 + 1).sum().where(lambda k: k > 0); Q = sq.rolling(n, min_periods=n // 2 + 1).sum()
    F[f"follow_liq_vol{n}"] = -P.fact(Q / V); F[f"liqshare{n}"] = -P.fact(Q / q.rolling(n, min_periods=n // 2 + 1).sum().where(lambda k: k > 0)); F[f"liqall{n}"] = P.fact(q.rolling(n, min_periods=n // 2 + 1).sum() / V)
    F[f"taker{n}"] = P.fact(ag.rolling(n, min_periods=n // 2 + 1).sum() / V)
    if n > 3: F[f"follow_liq_oi{n}"] = -P.fact(Q / oi.rolling(n, min_periods=1).mean().where(lambda k: k > 0))
    F[f"oichg{n}"] = P.fact(np.log(oi.where(oi > 0)).diff(n)); F[f"lsr_chg{n}"] = P.fact(np.log((nl + 1) / (ns + 1)).diff(n))
F["lsr"] = P.fact(np.log((nl + 1) / (ns + 1)).where(nl + ns > 20)); F["heads"] = P.fact(np.log((nl + ns).where(nl + ns > 5))); F["oi_vol"] = P.fact(np.log(oi.where(oi > 0) / v.rolling(30, min_periods=10).mean().where(lambda k: k > 0)))
F["usshare"] = P.fact(np.log(usd.rolling(30, min_periods=10).mean().where(lambda k: k > 100))) - np.log(np.where(P.med1 > 0, P.med1, np.nan))
if __name__ == "__main__":
    U = {"100": P.uni(100), "200": P.uni(200)}; o = sweep(P, "kraken", F, U, Hs=(3, 7, 14, 28), a="2022-05-01")
    for k in ("follow_liq_vol14|100|fifth|14", "follow_liq_vol7|100|fifth|14", "liqshare14|100|fifth|14", "lsr|100|fifth|14", "taker14|100|fifth|14"):
        y = o[k]; print(k, "net", {int(a): round(st(g)["sh"], 1) for a, g in y.groupby(y.index.year)})
