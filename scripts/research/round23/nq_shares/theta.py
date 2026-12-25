"""How many orders are needed? Smallest change worth an order, against IBKR's minimum fee and against no fee, by account size (funds at today's price)."""
import sys
from book import *
ps = {t: shares.market(t) for t in shares.TAGS if (shares.D / f"grid_{shares.TAGS[t]}.npz").exists()}
R, r, ws = weights(ps); q = {t: parts(p) for t, p in ps.items()}; rows = []
for cn, c in (("free", free), ("ib", ib)):
    for E in (5e3, 1e4, 25e3, 5e4, 1e5):
        for th in (0, .05, .1, .2, .3, .5):
            x = simulate(q, ws, E, com=c, scale=TODAY, fixed=True, theta=th); s = lib.stats(x); rows.append(dict(com=cn, E=E, theta=th, cagr=s["cagr"], sr=s["sharpe"], sr22=lib.stats(x[:"2022"])["sharpe"], sr23=lib.stats(x["2023":])["sharpe"], orders=round(x.attrs["orders"], 1), cost=round(x.attrs["cost_bp"], 2)))
t = pd.DataFrame(rows); t.to_csv(shares.D / "theta.csv", index=False)
for v in ("sr", "cagr", "orders"): print(v); print(t.pivot(index=["com", "E"], columns="theta", values=v).to_string())
