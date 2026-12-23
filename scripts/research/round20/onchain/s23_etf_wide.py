"""Spot ETF flow: how late can one be, and what the chain earns when the procedure must also choose the definition, the coin, the side, the hour and the holding rule (everything I looked at), from earlier days only."""
import sys, numpy as np, pandas as pd
from lib import H, st, yr, log, ex_best
from flowlib import book, sim4
from etfgrid import F, idx, oo, ff, defs, grid, chain
v = defs(F.btc)["vote"]; print("vote on all three until the next figure, by hour of entry after midnight:", {h: (st(x := sim4(book(v, idx, h, 72), oo, ff))["cagr"], st(x)["sh"]) for h in (0, 4, 8, 12, 16, 20, 24, 28, 32, 36, 48)})
W = grid(F.btc); res = {}
for K in (1, 10, 50): x, pk, R, names, w = chain(W, K); res[K] = x; x2 = chain(W, K, .0014)[0]; print(f"WIDE ROLLING, {len(W)} versions, best {K}:", st(x), yr(x), "| 2x cost", st(x2)["cagr"], "| ex best year", ex_best(x), "| without best 10 days", st(x.drop(x.nlargest(10).index))["cagr"], pk)
x = res[10]; sh = R.mean(0) / R.std(0) * 365 ** .5; print("share of versions positive", round(float((R.mean(0) > 0).mean()), 2), "median Sharpe", round(float(np.median(sh)), 2)); ix = pd.Series(sh, pd.MultiIndex.from_tuples([tuple(n.split("|")) for n in names])); [print("  ", dict(ix.groupby(level=l).median().round(2))) for l in range(5)]
log("etf flow wide grid", [dict(name=n, sh=round(float(s), 2)) for n, s in zip(names, sh)] + [dict(name="wide rolling 10", **st(x), note=yr(x))])
rng = np.random.default_rng(9); N = int(sys.argv[1]) if len(sys.argv) > 1 else 60; q = []
for i in range(N): z, *_ = chain(grid(pd.Series(np.roll(F.btc.to_numpy(), int(rng.integers(30, len(F) - 30))), F.index)), 10); q.append(st(z)["sh"])
q = np.array(q, float); print("placebo of the whole search", N, "mean %.2f 95th %.2f as good %.3f" % (q.mean(), np.quantile(q, .95), (q >= st(x)["sh"]).mean())); x.index.name = "date"; x.to_frame("ret").to_csv(H / "returns_etf_flow_follow.csv")
