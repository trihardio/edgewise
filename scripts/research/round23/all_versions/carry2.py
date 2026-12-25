"""Small Coin Carry: sensitivity of the small set, a day late, and random sets; saves the returns."""
from carry import *
G = pd.read_pickle(cc.D.replace("carry/data", "review_carry/data") + "grid_feas.pkl"); ALL = [(int(a), int(b), int(c), float(e), bool(f)) for a, b, c, e, f in G.columns]; tb = pd.Series(TB, IDX).reindex(G.index); Y = lambda r: r["2021":]
P = lambda k: {y: [ALL[i] for i in np.argsort(-G[G.index.year < max(y, 2021)].sub(tb[G.index.year < max(y, 2021)], axis=0).mean().to_numpy(), kind="stable")[:k]] for y in range(2020, 2027)}
P1 = P(1); live = Y(run(lambda y: P1[y])); live2 = Y(run(lambda y: P1[y], mult=2.)); show("live", live, live2); save("small_coin_carry_live", live)
def do(nm, ch, k):
    a, b = Y(run(ch)), Y(run(ch, mult=2.)); go("small_coin_carry", nm, k, a, b); print("      minus live, t:", *map(float, diff_t(a, live)), "| without 2021:", *map(float, diff_t(a["2022":], live["2022":])), "| 2x:", *map(float, diff_t(b, live2)), flush=True); return a
six = lambda h, l=0., s=True: [(n, a, h, l, s) for n in (7, 14, 30) for a in (10, 20)]
r = do("6: 7/14/30 days x 10/20 slots, hold 20", lambda y: six(20), 6); save("small_coin_carry_six", r)
for h in (10, 40): do(f"6 with hold {h}", lambda y: six(h), 6)
do("6 without swapping", lambda y: six(20, 0., False), 6); do("3: 7/14/30 days, 10 slots", lambda y: [(n, 10, 20, 0., True) for n in (7, 14, 30)], 3); do("3: 7/14/30 days, 20 slots", lambda y: [(n, 20, 20, 0., True) for n in (7, 14, 30)], 3); do("1: 14 days, 20 slots", lambda y: [(14, 20, 20, 0., True)], 1)
for k in (3, 5): Q = P(k); do(f"best {k} each January", lambda y: Q[y], k)
rng = np.random.default_rng(4); q = [st(Y(run(lambda y, z=[ALL[i] for i in rng.choice(72, 6, False)]: z))) for _ in range(12)]; print("12 random sets of 6: a year", np.percentile([x["cagr"] for x in q], [0, 50, 100]), "sharpe", np.percentile([x["sharpe"] for x in q], [0, 50, 100]), "fall", np.percentile([x["dd"] for x in q], [0, 50, 100]))
for x in (live, r): print("daily", round(float((x > 0).mean()), 3), "weekly", round(float(((1 + x).resample("W").prod() > 1).mean()), 3), "monthly", round(float(((1 + x).resample("ME").prod() > 1).mean()), 3), "worst day", x.idxmin().date(), round(float(x.min()) * 100, 2), "best day", x.idxmax().date(), round(float(x.max()) * 100, 2), "without 8 Feb 2026", st(x.drop(x.index[x.index.normalize().isin([pd.Timestamp("2026-02-07", tz="UTC"), pd.Timestamp("2026-02-08", tz="UTC")])]))["cagr"])
PRE.clear(); _p = cc.prep; cc.prep = lambda N, mult=1.: _p(N, mult, lag=1)
show("a day late: live", Y(run(lambda y: P1[y]))); show("a day late: six", Y(run(lambda y: six(20))))
