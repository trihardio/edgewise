"""Break tests on my rebuild. python tests.py nets|fills|noise|names|luck"""
from run2 import *
D = load(); d = D["days"]; net = np.load(ME / "data/net_lab.npy"); y = d.year.to_numpy(); what = sys.argv[1]; b0 = d.searchsorted(pd.Timestamp("2011-01-01"))
def go(n, DD=D, nt=net, k={}, **kw): B = Book(DD, nt, **k); B.weights(); q = B.run(B.target(), **kw); z = show(n, q, d); return B, q, z
if what == "nets":
    A = {s: np.load(ME / f"data/net_{s}.npy") for s in "pqrsu"}; A["mean of five"] = np.mean([A[s] for s in "pqrsu"], 0)
    for s, a in A.items(): B, q, z = go(f"round 19 reviewer's own nets, {s}", nt=a)
    np.save(ME / "data/ret_ownnets.npy", q["ret"]); show("   neural voters only", B.run(B.target(a=0.)), d)
    for c in (2.,): B = Book(D, A["mean of five"], cx=c); B.weights(); show("   mean of five, 2x costs", B.run(B.target()), d)
if what == "fills":
    B, q, z = go("base"); W = B.target(); np.save(ME / "data/ret_mine.npy", q["ret"]); o = q["ret"][b0:]; pd.DataFrame(dict(date=d[b0:].date, ret=o.round(8))).to_csv(ME / "returns_rebuilt_idx_vote_book.csv", index=False)
    for n, k in (("one session late", dict(lag=1)), ("no interest", dict(rate=0 * rates(d))), ("2x costs, same voters", dict(cx=2.)), ("extra 0.5% a side", dict(slip=.005)), ("Rp 1 bn", dict(cap=1e9)), ("Rp 5 bn", dict(cap=5e9)), ("Rp 100m that really grows", dict(const=False)), ("no 10% cap", dict(cmax=1.)), ("trading band 2%", dict(band=.02))): show(n, B.run(W, **k), d)
    B2, _, _ = go("2x costs, voters chosen at 2x", k=dict(cx=2.)); go("all fills at the day's average price", load("vw")); go("voters scored and run as growing accounts", k=dict(const=False))
    for n, P in (("all 904 versions vote", ({Y: np.arange(len(LV)) for Y in range(2010, 2028)}, {Y: np.arange(len(NV)) for Y in range(2010, 2028)})), ("best 10 and 5", ({Y: v[:10] for Y, v in B.PL.items()}, {Y: v[:5] for Y, v in B.PN.items()}))): B.weights(*P); show(n, B.run(B.target()), d)
if what == "noise":
    Z = []
    for s in range(30):
        g = np.random.default_rng(s); wk = np.arange(len(d)) // 5; miss = (g.random((wk[-1] + 1, D["C"].shape[1])) < .10)[wk]; B = Book({**D, "nobuy": D["nobuy"] | miss}, net); B.weights(); z = stat(B.run(B.target())["ret"], d); Z.append((z["cagr"], z["sharpe"], z["dd"], z["ex1"], z["ex2"]))
    print("30 runs in which one stock-week in ten cannot be bought; 5th, 50th, 95th percentile: cagr, sharpe, fall, without best year, without best two"); print(np.percentile(np.array(Z, float), [5, 50, 95], axis=0).round(2))
if what == "names":
    B = Book(D, net); B.weights(); W = B.target(); q = B.run(W, pnl=True); r = pd.Series(q["ret"], d)["2011":]; pn = pd.DataFrame(np.log1p(1) * 0 + q["pnl"][b0:], d[b0:], D["names"]); T = pn.sum().sort_values(ascending=False); print("sum of daily gains", round(T.sum(), 2), "best ten", {k: round(v, 2) for k, v in T.head(10).items()}, "worst five", {k: round(v, 2) for k, v in T.tail(5).items()})
    for Y in (2021, 2025, 2026): t = pn[pn.index.year == Y].sum().sort_values(ascending=False); print(Y, "sum", round(t.sum(), 2), {k: round(v, 2) for k, v in t.head(8).items()}, "names held", int((q["H"][y == Y].max(0) > 0).sum()))
    for n in (5, 10, 20): V = W.copy(); V[:, [list(D["names"]).index(c) for c in T.index[:n]]] = 0; show(f"never owning its {n} best names", B.run(V), d)
    x = r.sort_values(ascending=False); print("days", len(r), "without best 10, 20 days: a year", [round(100 * ((1 + r.drop(x.index[:k])).prod() ** (243 / len(r)) - 1), 1) for k in (10, 20)], "best days", {str(a.date()): round(100 * v, 1) for a, v in x.head(5).items()}, "worst", {str(a.date()): round(100 * v, 1) for a, v in x.tail(5).items()})
    H = q["H"]; F = B.S.a["F"]; dr = np.vstack([F[:1] * 0, F[1:] / F[:-1] - 1]); hp = np.vstack([H[:1] * 0, H[:-1]]) > .002; bad = np.argwhere(hp & (abs(dr) > .36) & (y >= 2011)[:, None]); print("held moves over 36% a day", [(str(d[a].date()), D["names"][b], round(float(dr[a, b]), 2), round(float(H[a - 1, b]), 3)) for a, b in bad][:12])
    X = pd.Series(D["X"], d).pct_change()["2011":]; m = lambda s: (1 + s).resample("ME").prod() - 1; print("beta to IHSG day, month", round(r.cov(X) / X.var(), 2), round(m(r).cov(m(X)) / m(X).var(), 2), "alpha a year from monthly fit", round(1200 * (m(r).mean() - m(r).cov(m(X)) / m(X).var() * m(X).mean()), 1), "IHSG", stat(X.fillna(0).to_numpy(), X.index)["cagr"])
    s = D["src"]; ch = np.diff(H, axis=0, prepend=H[:1]); buy = (ch > .005) & D["tr"]; print("share of buying weight by source of the open", {Y: {int(k): round(float(ch[(y == Y)[:, None] & buy & (s == k)].sum() / ch[(y == Y)[:, None] & buy].sum()), 2) for k in (1, 2, 3, 4)} for Y in (2015, 2020, 2021, 2023, 2024, 2025, 2026)})
    v = np.where(H > .005, D["v20"], np.nan); print("median 20-day value of a holding, Rp bn", {Y: round(float(np.nanmedian(v[y == Y])) / 1e9, 1) for Y in range(2011, 2027)}); R = np.where(H > .005, D["R"], np.nan); print("share of holdings quoted under Rp 200", {Y: round(float(np.nanmean(R[y == Y][np.isfinite(R[y == Y])] < 200)), 2) for Y in (2012, 2016, 2021, 2025, 2026)})
    lo = np.where(D["v20"] < 3e9, 0, W); show("only names over Rp 3 bn a day", B.run(lo), d); lo = np.where(D["v20"] < 1e10, 0, W); show("only names over Rp 10 bn a day", B.run(lo), d); dec = r["2026-12"]; print("December 2026", round(100 * ((1 + dec).prod() - 1), 1), "2020-26", stat(q["ret"], d, 2020)["cagr"], stat(q["ret"], d, 2020)["dd"])
if what == "luck":
    pool = D["pool"]; st = D["smp"]; O = {"rules' own lists": [], "any tradable stock": []}
    for lab in O:
        for s in range(12):
            g = np.random.default_rng(100 + s); u = g.standard_normal(st.shape).astype("float32"); n = np.empty_like(u); n[0] = u[0]
            for t in range(1, len(u)): n[t] = .98 * n[t - 1] + .2 * u[t]                                  # a slow random rank, so names turn over about as slowly as the nets'
            own = lab[0] == "r"; nn = pd.DataFrame(np.where(pool & ((net_s := np.nan_to_num(pd.DataFrame(net).rank(axis=1, pct=True).to_numpy())) >= .8 if own else True), n, np.nan)).rank(axis=1, pct=True).to_numpy("float32")
            rs = pd.DataFrame(np.where(D["lead"] & (st >= .85) if own else pool, u, np.nan)).rank(axis=1, pct=True).to_numpy("float32"); DD = {**D, "smp": .95 + .05 * rs, "lead": np.isfinite(rs)}; B = Book(DD, nn); B.weights(); z = stat(B.run(B.target())["ret"], d); O[lab].append((z["cagr"], z["sharpe"], z["dd"]))
        print(lab, "median", np.median(np.array(O[lab], float), 0).round(2), "best", np.array(O[lab], float).max(0).round(2), flush=True)
