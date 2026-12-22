from book import *; from stress import fixed
D = load("yh"); F = features(D); days = pd.DatetimeIndex(D["days"]); t1 = days.searchsorted(pd.Timestamp("2003-01-01"))
for v in (("mom", 10, 1, 1, 3), ("calm", 7, 1, 1, 3), ("mom", 10, 0, 0, 0)):
    A = {}
    for cm in (0., 1., 2.):
        e, x, t = run(D, F, v, t1, cm=cm); A[cm] = pd.DataFrame(t, columns=["i", "a", "b", "r", "pnl"]); yrs = (len(e) - t1) / 252
        print(v, cm, "CAGR", round(((e[-1] / 1e8) ** (1 / yrs) - 1) * 100, 1), "trades", len(t), "mean", round(t[:, 3].mean() * 100, 2), "median hold", np.median(t[:, 2] - t[:, 1]), "exposure", x[t1:].mean().round(2), "win", (t[:, 3] > 0).mean().round(2))
    m = A[1.].merge(A[2.], on=["i", "a"]); same = m[m.b_x == m.b_y]; print("  same trades", len(m), "cost gap per trade %", round((same.r_x - same.r_y).mean() * 100, 2), "same exit", len(same))
