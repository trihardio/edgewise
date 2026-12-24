"""The gain cap on Big Money Lean: neighbours of the setting, yearly choice of the setting, the difference to the book without it, and the same number of coins dropped at random."""
from p3lib import *
r, f, _ = rl.returns(); days = rl.days; ix = days + pd.Timedelta(days=1); s1 = len(days) - 1; Z = np.load(H / "data/p3_base.npz"); rng = np.random.default_rng(1)
S0 = {"avg": pd.Timestamp("2023-11-02"), "chain": pd.Timestamp("2024-07-01")}
net = lambda y: pd.Series(rl.pnl(y, r, f, .0015)[0], ix).iloc[:s1]
for nm in ("chain", "avg"):
    W = Z[nm]; b = net(W); b = b[b.index >= S0[nm]]; G = {}
    print(nm, "as is", sm(b))
    for hi in (.015, .02, .03, .04, .05, .07):
        for win in (10, 20, 30, 45, 60, 90): x = net(cap_pnl(W, r, f, None, hi, win)); G[hi, win] = x[x.index >= S0[nm]]
    print("   Sharpe by gain limit (rows) and days looked back\n", pd.DataFrame({w: {h: rl.stat(G[h, w])["sharpe"] for h in (.015, .02, .03, .04, .05, .07)} for w in (10, 20, 30, 45, 60, 90)}).to_string())
    print("   a year, %\n", pd.DataFrame({w: {h: rl.stat(G[h, w])["cagr"] for h in (.015, .02, .03, .04, .05, .07)} for w in (10, 20, 30, 45, 60, 90)}).to_string())
    A = pd.DataFrame({"none": b} | G); out = []                                         # every half year the setting (or no cap) with the best Sharpe so far
    for a in [t for t in pd.date_range(b.index[0] + pd.DateOffset(months=6), b.index[-1], freq="MS") if t.month in (1, 7)]:
        p = A[A.index < a - pd.Timedelta(days=1)]; k = (p.mean() / p.std()).idxmax(); q = A[(A.index >= a) & (A.index < a + pd.DateOffset(months=6))]; out.append((str(a.date()), k, q[k], q["none"]))
    print("   chosen every half year:", [(a, k) for a, k, *_ in out], "\n   with", sm(pd.concat([o[2] for o in out])), "\n   without", sm(pd.concat([o[3] for o in out])))
    C = cap_pnl(W, r, f, None, .03, 30); x = G[.03, 30]; d = x - b; wk = d.resample("W").sum(); hit = (C == 0) & (W != 0)
    print("   3% in 30 days: difference a year", (d.groupby(d.index.year).sum() * 100).round(1).to_dict(), "weekly t", round(float(wk.mean() / wk.std() * len(wk) ** .5), 2), "| coin-days dropped", int(hit.sum()), "coins", int(hit.any(0).sum()), "| 5 best coins' share of the difference:",
          [(rl.C[i][:-4], round(100 * float(v), 1)) for i, v in sorted(enumerate((((C - W) * (r - f))[ix >= S0[nm]]).sum(0)), key=lambda z: -z[1])[:5]])
    # random twin: the same runs of days, moved to another held coin on the same side
    base, own, nul = rl.stat(b)["sharpe"], rl.stat(x)["sharpe"], []
    runs = [];
    for c in np.flatnonzero(hit.any(0)):
        t = np.flatnonzero(hit[:, c]); cut = np.flatnonzero(np.diff(t) > 1); a = 0
        for e in [*cut, len(t) - 1]: runs.append((t[a], t[e] + 1, np.sign(W[t[a], c]))); a = e + 1
    for _ in range(300):
        Y = W.copy()
        for a, e, s in runs:
            k = np.flatnonzero(W[a] * s > 0)
            if len(k): Y[a:e, rng.choice(k)] = 0
        y = net(Y); nul.append(rl.stat(y[y.index >= S0[nm]])["sharpe"])
    print("   Sharpe without", base, "with", own, "| random twins: mean", round(np.mean(nul), 2), "95th", round(np.percentile(nul, 95), 2), "as good", sum(n >= own for n in nul), "of 300; runs", len(runs))
