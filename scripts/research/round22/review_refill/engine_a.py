"""Leveraged Engine A (round 19, in the accounts): the reviewer's run() keeps the funds at the held weight each day without paying for it. Here the shares are really held:
a trade happens when the engine changes a fund's step, or every day (paid)."""
import os
import sys

sys.dont_write_bytecode = True
from common import *

os.chdir(RS / "round19/review_us_leverage")
sys.path.insert(0, ".")
src = Path("run5.py").read_text(encoding="utf-8")
ns = {"__name__": "part", "__file__": "run5.py"}
import checks as K

R, D = K.parts()
T_ = (R + D) / 2
E = pd.concat([K.book(R * 4, .8)[:"2008"], K.book(T_ * 3, .6)["2009":]])
L = np.array([K.LEV[a] for a in K.A])
W = (E / L).shift(1).fillna(0).to_numpy()
on, it, c = K.FO.to_numpy(), K.FI.to_numpy(), K.cash.to_numpy()


def held(W, cost=.0005, daily=False):
    """W[t] wanted at the open of day t. The rest is cash. daily: back to the wish every open, paid; otherwise a fund trades only when its wish changes."""
    n = len(W)
    v, cash, out, wish = np.zeros(W.shape[1]), 1., np.zeros(n), np.zeros(W.shape[1])
    for t in range(n):
        E0 = v.sum() + cash
        v, cash = v * (1 + on[t]), cash * (1 + c[t])
        e = v.sum() + cash
        go = np.ones(len(v), bool) if daily else np.abs(W[t] - wish) > 1e-12
        x = np.where(go, W[t] * e, v)
        if x.sum() > e and not daily:                      # drifted funds plus the new wish are more than the account: all back to the wish
            x = W[t] * e
        fee = np.abs(x - v).sum() * cost
        cash += v.sum() - x.sum() - fee
        v, wish = x * (1 + it[t]), W[t].copy()
        out[t] = (v.sum() + cash) / E0 - 1
    return pd.Series(out, E.index)["2004":]


f = read("data/A_like_for_like.csv")
old = K.run(E, cost=.0005)["2004":]
print("gap to the reviewer's file", float((old - f).abs().max()))
for a in ("2004", "2016", "2022"):
    show(f"from {a}: resized for free (delivered)", f[a:])
    show(f"from {a}: ONE ACCOUNT, back to the wish daily, paid", held(W, daily=True)[a:])
    show(f"from {a}: ONE ACCOUNT, shares held between steps", held(W)[a:])
save("engine_a", held(W))
