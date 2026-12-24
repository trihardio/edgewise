"""Averaged Crash Net (twelve versions: all four depths, holds of 1, 4, 12 and 24 hours, the 20, 40 and 100 most traded coins, sell at 80% back): trades, days, clusters."""
import sys, pathlib; sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent; RS = HERE.parents[1] / "round20/review_statarb"; sys.path.insert(0, str(RS))
from c3_sim import *
e = load("ev_0.001_1.parquet"); K = [("5/7/10/14", h, t, 1, 0) for h in HS for t in (20, 40, 100)]; T = []
R12 = []
for k in K:
    r, t = sim(e, *k, trades=True); R12.append(r); T.append(t.assign(k=str(k)))
t = pd.concat(T); t = t[t.ts >= pd.Timestamp("2021-01-01").timestamp()]; t["pnl"] = t.w * t.ret / 12; t["day"] = t.ts // 86400
o = t.groupby(["sym", "ts", "mi"]).agg(pnl=("pnl", "sum"), ret=("ret", "mean")); d = t.groupby("day").pnl.sum(); print("orders filled", len(o), "won", round(100 * float((o.ret > 0).mean()), 1), "mean", round(100 * float(o.ret.mean()), 2), "% | days with fills", len(d), "won", round(100 * float((d > 0).mean()), 1), "t by day", round(float(d.mean() / d.std() * len(d) ** .5), 1))
n = t.groupby(["day"]).sym.nunique(); big = d[n[n >= 10].index]; print("days with ten or more coins hit", len(big), "won", round(100 * float((big > 0).mean()), 1), "make", round(float(big.sum() / d.sum()), 2), "of the money")
on = idx.year > 2020; s = pd.Series(np.mean(R12, axis=0)[on], idx[on], name="ret"); s.index.name = "date"; s.round(8).to_csv(HERE / "returns_crash_net_twelve.csv"); print({k: round(float(v), 2) for k, v in stats(s.to_numpy()).items()}, years(s.to_numpy(), s.index))
w = (1 + s).groupby(pd.Grouper(freq="W")).prod() - 1; m = (1 + s).groupby(pd.Grouper(freq="ME")).prod() - 1; print("green days", round(100 * float((s[s != 0] > 0).mean()), 1), "weeks", round(100 * float((w[w != 0] > 0).mean()), 1), "months", round(100 * float((m > 0).mean()), 1), "worst day", round(100 * float(s.min()), 2), s.idxmin().date())
two = np.mean([sim(e, *k, mult=2.0)[on] for k in K], axis=0); print("twice the costs", {k: round(float(v), 2) for k, v in stats(two).items()}); f1 = load("ev_0.01_0.parquet"); x = np.mean([sim(f1, *k)[on] for k in K], axis=0); print("must trade 1% through", {k: round(float(v), 2) for k, v in stats(x).items()}, years(x, s.index))
