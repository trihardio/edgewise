"""Crash Net: the version picked each January (live) against the average of all 384, from the round 20 reviewer's stored daily results (read only)."""
import sys, itertools, pathlib; sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent; RS = HERE.parents[1] / "round20/review_statarb"; sys.path.insert(0, str(RS))
from c3_sim import *
keys = list(itertools.product(SETS, HS, [20, 40, 100], [1, 0], [0, 1])); yr = idx.year.to_numpy(); on = yr > 2020; days = idx[on]
f = lambda r: {k: round(float(v), 2) for k, v in stats(r).items()}; Y = lambda r: {int(k): round(float(v), 1) for k, v in dict(years(r, days)).items()}
sh = lambda A: A.mean(1) / (A.std(1) + 1e-12)
def chain(M, n):
    out = np.zeros(ND)
    for y in range(2021, 2027):
        k = np.argsort(-sh(M[:, yr < y]))[:n]; out[yr == y] = M[k][:, yr == y].mean(0)
    return out[on]
LIVE = ("5/7/10/14", 1, 20, 1, 0)
for name, what in (("0.001_0", "as tested"), ("0.001_1", "orders one bar late, as live"), ("0.01_0", "price must trade 1% through"), ("0.02_0", "price must trade 2% through")):
    M = np.load(RS / f"data/V_ev_{name}.npy"); M = M if M.shape[0] == 384 else M.T; print("==", what, M.shape)
    one, avg = chain(M, 1), M[:, on].mean(0); print("picked each January", f(one), Y(one)); print("live version, all years", f(M[keys.index(LIVE)][on]), Y(M[keys.index(LIVE)][on])); print("average of 384", f(avg), Y(avg))
    for n in (5, 20, 60): print("  best", n, f(chain(M, n)))
    d = pd.Series(avg - one * avg.std() / one.std(), days); print("difference at equal risk, points a year", (100 * d.groupby(d.index.year).sum()).round(1).to_dict(), "t", round(float(d.mean() / d.std() * len(d) ** .5), 2))
    if name == "0.001_1":
        s = pd.Series(avg, days, name="ret"); s.index.name = "date"; s.round(8).to_csv(HERE / "returns_crash_net_average.csv"); w = (1 + s).groupby(pd.Grouper(freq="W")).prod() - 1; m = (1 + s).groupby(pd.Grouper(freq="ME")).prod() - 1
        print("green days", round(100 * float((s[s != 0] > 0).mean()), 1), "weeks", round(100 * float((w[w != 0] > 0).mean()), 1), "months", round(100 * float((m > 0).mean()), 1), "worst day", round(100 * float(s.min()), 2), s.idxmin().date(), "days with trades", int((s != 0).sum()))
        b = s.sort_values(); print("without the best 5 days", f(s.where(~s.index.isin(b.index[-5:]), 0).to_numpy()), "best", b.tail(5).mul(100).round(1).to_dict())
        g = {k: i for i, k in enumerate(keys)}; S = pd.Series({k: float(stats(M[i][on])["sh"]) for k, i in g.items()}); print("Sharpe of the 384", S.quantile([0, .25, .5, .75, 1]).round(2).tolist()); [print(" by", c, S.groupby([k[j] for k in S.index]).mean().round(2).to_dict()) for j, c in enumerate(("depths", "hours", "coins", "target", "six"))]
        rng = np.random.default_rng(1); z = [stats(np.concatenate([M[rng.integers(384)][yr == y] for y in range(2021, 2027)])) for _ in range(500)]; k = "sh"; print("a version drawn blind each year: Sharpe 5/50/95%", np.percentile([float(q[k]) for q in z], [5, 50, 95]).round(2).tolist())
e = load("ev_0.001_1.parquet"); print("events", len(e), "days", e.ts.floordiv(96 * 900).nunique() if e.ts.max() > 1e8 else "")
two = np.mean([sim(e, *k, mult=2.0)[on] for k in keys[::8]], axis=0); one8 = np.mean([sim(e, *k)[on] for k in keys[::8]], axis=0); print("48 of the versions: costs as tested", f(one8), "twice", f(two))
