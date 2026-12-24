"""Opening Auction Pairs: short the k lowest, buy the k highest of the walk-forward model at the opening auction, close in the closing auction. Rolling yearly choice, luck checks, costs, by year.
Signal `pun` = model2 on a gap that misses the real one by the measured 09:27-to-open error, so the pick never sees the exact print it is filled at. 1x = half the money long, half short."""
import numpy as np, pandas as pd, sys
from pathlib import Path
D = Path(__file__).resolve().parent / "data"; SIDE = .0005
a = pd.read_parquet(D / "pred3.parquet"); a = a[a.oc.abs() < .8].reset_index(drop=True); a["ab"] = (a.groupby("d").atr.rank(pct=True) * 10).clip(upper=9.99).astype(int)
sr = lambda z: z.mean() / z.std() * 252 ** .5
def dd(z): c = (1 + z).cumprod(); return (c / c.cummax().clip(lower=1) - 1).min()
def line(z, nm): y = (1 + z).groupby(z.index.year).prod() - 1; n = len(z) / 252; pr = lambda f: ((1 + z).groupby(z.index.to_period(f)).prod() > 1).mean() * 100; print(f"{nm:30s} cagr {((1 + z).prod() ** (1 / n) - 1) * 100:5.1f}% SR {sr(z):5.2f} dd {dd(z) * 100:4.0f}% bps {z.mean() * 1e4:5.1f} green {(z > 0).mean() * 100:.0f}/{pr('W'):.0f}/{pr('M'):.0f} worst {z.min() * 100:.1f}% | " + " ".join(f"{v * 100:.0f}" for v in y))
def legs(m, k, mn, w="eq", q=None):
    u = a[a.adv >= mn] if q is None else a[(a.adv >= mn) & q]; s = u[~(u.plow <= -.10)]; r1 = s.groupby("d")[m].rank(method="first"); r2 = u.groupby("d")[m].rank(method="first", ascending=False); return s[r1 <= k], u[r2 <= k]
def wm(v, w): return v.groupby("d").oc.mean() if w == "eq" else (v.oc / v.atr).groupby(v.d).sum() / (1 / v.atr).groupby(v.d).sum()
def book(m="pun", k=5, mn=1e8, w="eq", q=None, side=SIDE): s, l = legs(m, k, mn, w, q); return ((-wm(s, w) + wm(l, w)) / 2 - 2 * side).dropna()
if __name__ == "__main__":
    C = {f"{k}|{mn:.0e}|{w}": book("pun", k, mn, w) for k in (3, 5, 7, 10, 15) for mn in (5e7, 1e8, 2e8, 3e8) for w in ("eq", "iv")}; T = pd.DataFrame(C).fillna(0); print(len(T.columns), "versions; whole-span Sharpe net:"); print(T.apply(sr).round(2).to_dict())
    pk = {y: T[T.index.year < y].apply(sr).idxmax() for y in range(2015, 2027)}; z = pd.concat([T.loc[T.index.year == y, b] for y, b in pk.items()]); z.name = "ret"; print(pk); z.rename_axis("date").to_csv(D / "chain2.csv")
    line(z, "ROLLING CHAIN net"); line(z - .001, " 2x costs"); by = z.groupby(z.index.year).sum().idxmax(); line(z[z.index.year != by], f" without {by}"); av = T.mean(axis=1); av = av[av.index.year >= 2015]; line(av, "average of all versions, no choice"); line(2 * z, "chain, $1 long + $1 short")
    print(); base = book(); line(base, "k5 $100m eq (noisy gap)"); line(book("pu"), "k5 exact gap"); line(book("puc"), "k5 no gap at all"); line(book(q=a.raw >= 10), "raw>=10"); line(book(q=a.atr < .08), "atr<8%"); line(book(q=a.atr < .05), "atr<5%"); line(book(side=.0002), "0.02% a side")
    s, l = legs("pun", 5, 1e8); line((-wm(s, "eq") - .001).dropna(), "short leg vs SPY"); line((wm(l, "eq") - .001).dropna(), "long leg vs SPY")
    u = a[a.adv >= 1e8]; cell = u.groupby(["d", "ab"]).oc.mean().rename("cm"); f = lambda v: v.merge(cell, left_on=["d", "ab"], right_index=True).groupby("d").cm.mean(); line(((-f(s) + f(l)) / 2 - .001).dropna(), "same ATR tenth, all names"); rng = np.random.default_rng(3); R = []
    for i in range(20):
        u2 = u.assign(x=rng.random(len(u)).astype("float32")); r = u2.groupby(["d", "ab"]).x.rank(method="first"); n1 = s.groupby(["d", "ab"]).size().rename("n1"); n2 = l.groupby(["d", "ab"]).size().rename("n2"); u2 = u2.assign(r=r).merge(n1, left_on=["d", "ab"], right_index=True, how="left").merge(n2, left_on=["d", "ab"], right_index=True, how="left").fillna({"n1": 0, "n2": 0})
        zz = (-u2[u2.r <= u2.n1].groupby("d").oc.mean() + u2[(u2.r > u2.n1) & (u2.r <= u2.n1 + u2.n2)].groupby("d").oc.mean()) / 2 - .001; R.append((zz.mean() * 252, sr(zz.dropna())))
    print("20 random books, same number a day in the same ATR tenths: mean a year", np.round([min(r[0] for r in R), np.mean([r[0] for r in R]), max(r[0] for r in R)], 3), "Sharpe", np.round([min(r[1] for r in R), max(r[1] for r in R)], 2))
    for nm, v, sd in (("short", s, -1), ("long", l, 1)): x = sd * v.oc; print(nm, "n", len(v), "win", round((x > 0).mean(), 3), "avg win", round(x[x > 0].mean(), 4), "avg loss", round(x[x < 0].mean(), 4), "in ATR", round((x / v.atr).mean(), 4), "names", v.sym.nunique(), v.sym.value_counts().head(6).to_dict(), "median adv $m", round(v.adv.median() / 1e6), "atr", round(v.atr.median(), 3), "price", round(v.raw.median(), 1))
