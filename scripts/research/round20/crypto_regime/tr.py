"""Thrust book rolled year by year; its place next to the nine-book mix; mix and books on the days after a thrust."""
from lib import *
import warnings; warnings.filterwarnings("ignore")
X = pd.read_parquet(D / "tg.parquet"); m = pd.read_csv(D / "mix_base.csv", index_col=0, parse_dates=True).ret; R = books()
M = pd.read_parquet(D / "hr_mk.parquet"); mkd = (1 + M.mk).groupby(M.index.tz_localize(None).normalize()).prod() - 1; vol = mkd.rolling(30).std().shift(1); Xv = X.mul((.02 / vol).clip(upper=1).reindex(X.index).fillna(1), axis=0)
def sr(d): return d.mean() / d.std() * 365 ** .5
def roll(X, n, y0=2022):
    o = []
    for y in range(y0, 2027): s = sr(X[:f"{y - 1}-12-25"]); o.append(X.loc[str(y), s.nlargest(n).index].mean(axis=1)); 
    return pd.concat(o), s.nlargest(n).index[0]
def mixwith(x, nm):
    d = pd.concat([m, x], axis=1, join="inner").dropna()["2023":]; a, b = d.iloc[:, 0], d.iloc[:, 1]; best = {w: round(sr(a / a.std() * (1 - w) + b / b.std() * w), 2) for w in (0, .1, .2, .3)}; print(f"   {nm} corr with mix {a.corr(b):.2f} weekly {a.rolling(7).sum()[::7].corr(b.rolling(7).sum()[::7]):.2f}; Sharpe of mix with risk share 0/10/20/30%: {best}")
for nm, Q in (("1x", X), ("vol-sized", Xv)):
    for n in (1, 10, 50): x, top = roll(Q, n); log("thrust_roll", f"{nm} best {n}", x); mixwith(x, f"{nm} {n}"); print("   last top:", top)
    x = Q.mean(axis=1)["2022":]; log("thrust_roll", f"{nm} mean of all", x); mixwith(x, "all")
q = np.load(D / "tb.npz")["q"]; G = np.load(D / "tb.npz")["G"]; day = pd.Series(M.index[q[G[:, 4] >= 2.5]].tz_localize(None).normalize()).unique(); T = pd.concat([R, m.rename("mix"), mkd.rename("alts")], axis=1)["2022":"2026-11"]
f = pd.Series(T.index.isin(day), T.index); Y = pd.DataFrame({"same day": T[f].mean(), "next": T[f.shift(1, fill_value=False)].mean(), "next 3": T[(f.rolling(3).max().shift(1) > 0)].mean(), "other": T[f.rolling(4).max() == 0].mean()}) * 1e4; print("bp a day after a thrust", f.sum(), "days"); print(Y.round(1).T.to_string())
