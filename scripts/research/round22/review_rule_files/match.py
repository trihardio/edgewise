"""Opening Range v4, trade by trade: the lab's list against mine (all stocks bought by any of nine accounts)."""
import numpy as np, pandas as pd
from orb2_go import *
for n, w in (("old", "replay"), ("new", "design")):
    v = S[n] & (pd.DataFrame(np.nan_to_num(A[n]["V"] * A[n]["C"] * A[n]["rawk"])).rolling(140, min_periods=70).mean().to_numpy() * 7 >= 1e9); log = []; o = []
    for i in range(9): r = run(A[n], v, seed=i, start=ST[n], log=log, const=True); e = (1 + r).cumprod(); d = 1 - e / e.cummax(); o.append((round(100 * d.max(), 1), e[:d.idxmax()].idxmax().date(), d.idxmax().date(), round(r.attrs["open"], 1)))
    m = pd.DataFrame(log, columns="sym buy sell e x R ret size".split()); m["buy"] = m.buy.dt.normalize(); m["sell"] = m.sell.dt.normalize(); m["dist"] = m.ret / m.R; m = m.drop_duplicates(["sym", "buy"]); l = pd.read_csv(H / f"data/lab_trades_{w}.csv", parse_dates=["buy", "sell"]).drop_duplicates(["sym", "buy"])
    j = l.merge(m, on=["sym", "buy"], how="outer", suffixes=("_l", "_m"), indicator=True); b = j[j._merge == "both"]; print(n, "lab", len(l), "mine", len(m), "same stock and day", len(b), "| on those: lab mean", round(100 * b.ret_l.mean(), 2), "mine", round(100 * b.ret_m.mean(), 2), "corr", round(b.ret_l.corr(b.ret_m), 2), "same exit day", round((b.sell_l == b.sell_m).mean(), 2), "stop distance", round(b.dist_l.median(), 3), round(b.dist_m.median(), 3))
    for g, c in (("left_only", "ret_l"), ("right_only", "ret_m")): x = j[j._merge == g]; print("  ", g, len(x), "mean", round(100 * x[c].mean(), 2), "by year", x.groupby(x.buy.dt.year)[c].agg(["size", "mean"]).round(3).values.tolist())
    f = b.assign(d=(b.ret_l - b.ret_m)).sort_values("d"); print("   largest gaps", [(q.sym, str(q.buy.date()), str(q.sell_l.date()), str(q.sell_m.date()), round(100 * q.ret_l), round(100 * q.ret_m)) for q in pd.concat([f.head(4), f.tail(4)]).itertuples()]); print("   my falls", o[:5], flush=True)
