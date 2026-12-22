"""Where the trades sit: ATR%, tick size, value tier, exit reason. Description of the design trades, no version chosen here."""
from rule import *
m, f, P = setup(); S = signals(m, f, P); tk = P["tick"]; val = f["val20"].to_numpy()
for n in ("A", "B"):
    d = run(P, fills_open(P, S[n], START, END), **EXIT); d["tick"] = 100 * tk[d.e, d.j]; d["val"] = val[d.t, d.j] / 1e9; d["cost"] = .4 + 2 * d.tick; d["tp_net"] = 2 * d.atr - d.cost
    for c, b in (("atr", [0, .5, 1, 2, 3, 4, 6, 99]), ("tick", [0, .25, .5, 1, 3]), ("val", [0, 2, 5, 20, 100, 1e6]), ("tp_net", [-9, 0, 2, 4, 6, 99])):
        print(n, d.groupby(pd.cut(d[c], b)).pct.agg(n="count", win=lambda p: 100 * (p > 0).mean(), be=be, net="mean").round(1).T.to_string())
    print(n, d.groupby("why").pct.agg(n="count", win=lambda p: 100 * (p > 0).mean(), net="mean").round(1).T.to_string())
    s = d.groupby("j").pct.sum().sort_values(ascending=False); print(n, "names", len(s), "top 10 share of the sum", round(s.head(10).sum() / s.sum(), 2))
