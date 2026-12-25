from n1 import *
rk = ranks("refit", 60); rk = [r for r in rk]
SETS = {6: SIX, 12: [(K, E, M) for K in (3, 4, 5) for E in (5, 10) for M in (4, 7)], 18: [(K, E, M) for K in (3, 4, 5) for E in (5, 10) for M in (4, 7, 10)]}
two = lambda n, a, b: print(f"{n:28}", "live", *[stat(a['ret'])[k] for k in ('cagr', 'sharpe', 'dd')], "new", *[stat(b['ret'])[k] for k in ('cagr', 'sharpe', 'dd')], diff(b["ret"], a["ret"]), eq_(b["ret"], a["ret"]), flush=True)
xz = lambda r, i: xs(r, i)
for cx in (1., 2.):
    Pl = np.load(ME / f"data/N1_refit_{cx:.0f}.npy"); P = {k: plan(rk, V, cx) for k, V in SETS.items()}; live = acc(Pl, .02, 0, cx=cx)
    V = [(k, b) for k in P for b in BANDS]; R = {v: acc(P[v[0]], v[1], 1, cx=cx)["ret"] for v in V}; ch = {}
    for Y in range(2013, 2028): i = (yr >= 2011) & (yr < Y); ch[Y] = max(V, key=lambda v: xs(R[v], i))
    ny = np.r_[yr[1:], yr[-1]]; W = P[6].copy(); b = np.full(T, .02)
    for Y, c in ch.items(): W[ny == Y] = P[c[0]][ny == Y]; b[yr == Y] = c[1]
    q = acc(W, b, 1, cx=cx); print("picks", ch); print(line(f"January chain x{cx:.0f}", q)["years"]); two("  chain", live, q); np.save(ME / f"data/n6chain_{cx:.0f}.npy", q["ret"])
    if cx == 1:
        pd.DataFrame(dict(date=days[i0].date, ret=q["ret"][i0].round(8))).to_csv(ME / "returns_rebuilt_neural_averaged.csv", index=False)
        for k in P: print("  set", k, " ".join(f"{b_*100:g}%:{stat(R[(k, b_)])['cagr']}/{stat(R[(k, b_)])['sharpe']}/{stat(R[(k, b_)])['dd']}" for b_ in BANDS))
        lab = pd.read_csv(ME.parent / "costs_stocks/returns_neural_three_averaged.csv", parse_dates=["date"]).set_index("date")["ret"].reindex(days).fillna(0).to_numpy(); print("  corr with lab", np.corrcoef(lab[i0], q["ret"][i0])[0, 1], {k: v for k, v in stat(lab).items() if k != 'years'})
        Pl1, P6 = Pl, P[6]; vb_ = pd.read_csv(ME / "returns_rebuilt_vote_edge.csv")["ret"].to_numpy(); print("  corr with vote", np.corrcoef(vb_, q["ret"][i0])[0, 1], np.corrcoef(vb_, live["ret"][i0])[0, 1])
        for n, k in dict(decided_at_close=dict(pre=1), raw_opens=dict(P=X["Oraw"]), at_close=dict(P=X["C"]), day_average=dict(P=np.where(np.isfinite(X["vw"]), X["vw"], X["O"])), one_late=dict(lag=1), bn1=dict(cap=1e9), x3=dict(cx=3.)).items(): two(n, acc(Pl1, .02, 0, **k), acc(P6, .04, 1, **k))
        d = pd.Series(q["ret"], days)[i0]; print("  worst", d.min(), d.idxmin())
        w = [(v, stat(np.mean([book(rk, *v[:2], o, v[2]) for o in range(v[1])], 0))) for v in SETS[18]]; print("  each version, separate pots:", " ".join(f"{v}:{s['cagr']}/{s['sharpe']}/{s['dd']}" for v, s in w))
        for k in (10,): 
            o, n = live["pnl"], q["pnl"]; a, b2 = Pl1.copy(), P6.copy(); a[:, np.argsort(-o)[:k]] = 0; b2[:, np.argsort(-n)[:k]] = 0; two(f"without own best {k}", acc(a, .02, 0), acc(b2, .04, 1))
