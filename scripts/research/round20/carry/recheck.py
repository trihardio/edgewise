"""The saved chain against a fresh run of the edited engine, and the chain's own trade counts."""
import numpy as np, pandas as pd, eng as E, roll
from stress import again, perps, pick
A = roll.arrays(perps=perps); log = {}; x = again(A, log=log); s = pd.read_csv("returns_small_coin_carry.csv").ret.to_numpy()
print("largest daily difference", np.abs(x.to_numpy() - s).max(), len(x), len(s)); assert np.abs(x.to_numpy() - s).max() < 1e-6
t = pd.concat([pd.DataFrame(log[pick[y]], columns="pair a b net w".split()).query("a.dt.year == @y") for y in pick]); t["coin"] = t.pair.str.split(":").str[0]
print("trades", len(t), "coins", t.coin.nunique(), "entry days", t.a.nunique(), "win %", round((t.net > 0).mean() * 100, 1), "mean net %", round(t.net.mean() * 100, 2), "median hold", (t.b - t.a).dt.days.median()); print(t.groupby(t.a.dt.year).net.agg(["size", "mean"]).round(4).T.to_string())
c = t.assign(p=t.net * t.w)[t.a.dt.year >= 2025].groupby("coin").p.sum().sort_values(ascending=False); print("2025-26 share of the best 1, 5, 10 coins", [round(c.head(k).sum() / c.sum(), 2) for k in (1, 5, 10)], len(c))
