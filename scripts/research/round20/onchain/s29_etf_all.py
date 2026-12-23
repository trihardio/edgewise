"""ETF flow without any choice: the netted average of all 648 versions, whole sample, and the same for flows moved in time."""
import sys, numpy as np, pandas as pd
from lib import D, st, yr, log, ex_best
from etfgrid import F, grid, dayret, days
def avg(f, cost=.0007): W = grid(f); return pd.Series(dayret(sum(W.values()) / len(W), cost), days)
x = avg(F.btc); k = .2 / (x.std() * 365 ** .5); print("average of all versions", st(x), yr(x), "| 2x cost", st(avg(F.btc, .0014))["cagr"], "| ex best year", ex_best(x), "| t %.2f" % (x.mean() / x.std() * len(x) ** .5), "| from 2025", st(x["2025":]), "| scaled to 20%% volatility (%.1fx)" % k, st(x * k), yr(x * k), "| without best 10 days", st((x * k).drop(x.nlargest(10).index))["cagr"])
rng = np.random.default_rng(11); N = int(sys.argv[1]) if len(sys.argv) > 1 else 100; q = np.array([st(avg(pd.Series(np.roll(F.btc.to_numpy(), int(rng.integers(30, len(F) - 30))), F.index)))["sh"] for _ in range(N)], float); print("placebo", N, "mean %.2f 95th %.2f as good %.3f" % (q.mean(), np.quantile(q, .95), (q >= st(x)["sh"]).mean())); log("etf flow all versions", [dict(name="average of 648", **st(x), note=yr(x))]); x.index.name = "date"; x.to_frame("ret").to_csv(D / "etf_all.csv")
