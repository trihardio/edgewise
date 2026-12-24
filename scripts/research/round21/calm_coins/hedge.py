"""Winner Picker with its hedge leaning on the wild coins: short the 100 most traded coins in proportion to 1 + k (2 rank - 1) of their wildness instead of equally.
Memecoins pay 1% a side here (the lab's own test charged them 0.15%). The leaning is chosen each January from the years before (k = 0 is one of the choices)."""
import filt_lib as fl
import numpy as np
import pandas as pd

F, P = fl.F, fl.P
cl = pd.read_csv(fl.R / "round20/statarb/data/coins.csv")
meme = set(cl[(cl.exchange == "binance") & (cl.cls == "meme")].symbol)
is_meme = np.array([c.split(":")[1] in meme for c in P.cols])
P.side = np.where(is_meme, 5e-4 + 1e-2, P.side)
U = P.uni(100)
Z = pd.read_parquet(fl.R / "round19/ml_crypto/data/T_pick.parquet").astype(float).reindex(index=P.idx, columns=P.cols).fillna(0)
lr = np.log(P.c).diff()
out, tn = {}, {}


def book(M, H=7):
    M = (M.div(M.sum(axis=1), axis=0)).fillna(0).rolling(H, min_periods=1).mean()
    return (Z - M) / 2


flat = U.astype(float)
for n in (30, 90, 180):
    rk = lr.rolling(n, min_periods=int(n * .7)).std().where(U).rank(axis=1, pct=True).fillna(.5)
    for k in (.5, 1, 2):
        out[f"vol{n} k{k}"] = book(flat * (1 + k * (2 * rk - 1)).clip(lower=0))
out["flat"] = book(flat)
out["as built"] = (Z - flat.div(flat.sum(axis=1), axis=0).fillna(0)) / 2
rng = {}
for j in range(40):
    u = pd.DataFrame(np.random.default_rng(j).random((len(P.idx) // 90 + 1, len(P.cols)))).loc[np.arange(len(P.idx)) // 90].set_axis(P.idx).set_axis(P.cols, axis=1).where(U).rank(axis=1, pct=True).fillna(.5)
    rng[j] = F.pnl(P, book(flat * 2 * u))["2022":]
g = lambda z: z.mean() / z.std() * 365**.5  # noqa: E731
for c in (1, 2):
    D = pd.DataFrame({k: F.pnl(P, T, c) for k, T in out.items()})
    if c == 1:
        X = D
    for k in D:
        F.line(f"{k} costs x{c}", D[k], start="2022-01-01")
print("random leanings k1: median sharpe", round(np.median([g(x) for x in rng.values()]), 2), "best", round(max(g(x) for x in rng.values()), 2))
cand = [k for k in X if k != "as built"]
ch = []
for y in range(2022, 2027):
    p = X[(X.index >= "2021-07-20") & (X.index.year < y)][cand]
    b = (p.mean() / p.std()).idxmax()
    ch.append(X.loc[X.index.year == y, b]); print(y, b, end="; ")
x, b = pd.concat(ch), X["flat"]["2022":]
print(); F.line("yearly choice", x, start="2022-01-01")
d = x * b.std() / x.std() - b
print(f"gain over the flat hedge at equal risk {d.mean() * 36500:+.1f}% a year, t {d.mean() / d.std() * len(d)**.5:.2f}", (d.groupby(d.index.year).sum() * 100).round(1).to_dict(), "| raw", round((x - b).mean() * 36500, 1))
x.rename("ret").rename_axis("date").to_csv(fl.HERE / "data/picker_wild_hedge.csv"); b.rename("ret").rename_axis("date").to_csv(fl.HERE / "data/picker_flat_hedge.csv")
