"""Small Coin Carry, best five versions: a day late, and without the two best years."""
from carry import *
G = pd.read_pickle(cc.D.replace("carry/data", "review_carry/data") + "grid_feas.pkl"); tb = pd.Series(TB, IDX).reindex(G.index); Y = lambda r: r["2021":]
P = lambda k: {y: [(int(a), int(b), int(c), float(e), bool(f)) for a, b, c, e, f in G[G.index.year < max(y, 2021)].sub(tb[G.index.year < max(y, 2021)], axis=0).mean().sort_values(ascending=False, kind="stable").index[:k]] for y in range(2020, 2027)}
P5, P1 = P(5), P(1); r = Y(run(lambda y: P5[y])); x = r.copy(); t = tb.reindex(x.index); print("excess Sharpe over bills", round((x - t).mean() / (x - t).std() * 365 ** .5, 2), "without 2021", st(x["2022":])["cagr"], "without 2021 and 2024", st(x[~x.index.year.isin([2021, 2024])])["yrs"], "bills a year", round(100 * ((1 + t).prod() ** (365 / len(t)) - 1), 1))
PRE.clear(); _p = cc.prep; cc.prep = lambda N, mult=1.: _p(N, mult, lag=1)
show("a day late: live", Y(run(lambda y: P1[y]))); show("a day late: best five", Y(run(lambda y: P5[y])))
