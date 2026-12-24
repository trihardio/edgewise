"""Opening-auction short book on daily bars: yearly choice of score, number of names and weights from earlier years only; luck checks; costs; by year."""
import numpy as np, pandas as pd, sys
from pathlib import Path
D = Path(__file__).resolve().parent / "data"; COST = .0010  # 0.05% a side a stock, open and close auctions; hedge 0.01% round trip x2 legs below
a = pd.read_parquet(D / "pred2.parquet").merge(pd.read_parquet(D / "pred_open.parquet", columns=["sym", "d", "pr"]), on=["sym", "d"], how="left"); a = a[~(a.plow <= -.10) & (a.adv >= 1e8)].reset_index(drop=True)
a["pb"] = a.pu * a.atr; a["raw_oc"] = a.c / a.o - 1; a["qh"] = a.raw_oc - a.qday
def sr(z): return z.mean() / z.std() * 252 ** .5
def dd(z): c = (1 + z).cumprod(); return (c / c.cummax() - 1).min()
def line(z, nm): y = (1 + z).groupby(z.index.year).prod() - 1; n = len(z) / 252; print(f"{nm:34s} cagr {((1 + z).prod() ** (1 / n) - 1) * 100:6.1f}% SR {sr(z):5.2f} dd {dd(z) * 100:5.0f}% bps {z.mean() * 1e4:5.1f} green d{(z > 0).mean() * 100:.0f} w{((1 + z).groupby(z.index.to_period('W')).prod() > 1).mean() * 100:.0f} m{((1 + z).groupby(z.index.to_period('M')).prod() > 1).mean() * 100:.0f} worst {z.min() * 100:.1f}% | " + " ".join(f"{v * 100:.0f}" for v in y))
def book(u, s, k, w="eq", hedge="sday", cost=COST):
    v = u[u.groupby("d")[s].rank(method="first") <= k]; wt = 1 / v.atr.clip(lower=.01) if w == "iv" else pd.Series(1.0, index=v.index); wt = wt / wt.groupby(v.d).transform("sum")
    r = -(v.raw_oc * wt).groupby(v.d).sum() - cost; h = v.groupby("d")[hedge].first() - .0002 if hedge else 0; return r + h
C = {(s, k, w): book(a, s, k, w) for s in ("pr", "pu", "pb") for k in (3, 5, 7, 10, 15, 20) for w in ("eq", "iv")}; T = pd.DataFrame(C); T.columns = ["|".join(map(str, c)) for c in T.columns]
if __name__ == "__main__":
    ch = []; pick = {}
    for y in range(2015, 2027): b = T[T.index.year < y].apply(sr).idxmax(); pick[y] = b; ch.append(T.loc[T.index.year == y, b])
    z = pd.concat(ch); z.name = "ret"; print(pick); line(z, "ROLLING CHAIN 2015-26 1x net"); line(z - .0012, "  same at 2x costs"); y21 = z[z.index.year != 2021]; line(y21, "  without 2021")
    z.rename_axis("date").to_csv(D / "chain_daily.csv"); print()
    for nm, kw in {"pu|5 SPY hedge": {}, "pu|5 QQQ hedge": {"hedge": "qday"}, "pu|5 no hedge": {"hedge": None}}.items(): line(book(a, "pu", 5, **kw), nm)
    for nm, q in {"raw>=10": a.raw >= 10, "raw>=20": a.raw >= 20, "no r20>100%": a.r20 < 1, "no earnings": ~a.er, "gap up only": a.xg > 0, "adv>=200m": a.adv >= 2e8, "adv 100-300m": a.adv < 3e8, "atr<8%": a.atr < .08, "|gap|<5%": a.xg.abs() < .05}.items(): line(book(a[q], "pu", 5), "pu|5 " + nm)
    # luck: random names of the same ATR and liquidity third on the same days
    rng = np.random.default_rng(1); v = a[a.groupby("d").pu.rank(method="first") <= 5]; a["ab"] = a.groupby("d").atr.rank(pct=True).mul(10).clip(upper=9.99).astype(int); a["lb"] = a.groupby("d").adv.rank(pct=True).mul(3).clip(upper=2.99).astype(int)
    m = a.groupby(["d", "ab", "lb"]).raw_oc.mean().rename("mm"); v = a.loc[v.index].merge(m, left_on=["d", "ab", "lb"], right_index=True); g = -v.groupby("d").mm.mean() + v.groupby("d").sday.first() - .0012; line(g, "same ATR+size cell, same days"); print("ATR decile of picks", v.ab.value_counts(normalize=True).round(2).to_dict())
    f = -(v.raw_oc - v.mm).groupby(v.d).mean(); line(f - .0020, "picks against own cell (2 legs cost)")
    k = v.assign(q=v.groupby("d").sday.transform("first")); print("SPY day tercile bps:", (-(v.raw_oc - v.sday)).groupby(pd.qcut(v.sday, 3)).mean().mul(1e4).round(0).tolist(), "dow", (-(v.oc)).groupby(v.d.dt.day_of_week).mean().mul(1e4).round(0).tolist(), "prior vol (atr) half", (-(v.oc)).groupby(v.atr > .07).mean().mul(1e4).round(0).tolist())
    print("trades", len(v), "win", ((v.raw_oc - v.sday) < 0).mean().round(3), "avg win/loss", v.oc[v.oc < 0].mean().round(4), v.oc[v.oc > 0].mean().round(4), "names a year", v.groupby(v.d.dt.year).sym.nunique().to_dict(), "top names", v.sym.value_counts().head(12).to_dict())
