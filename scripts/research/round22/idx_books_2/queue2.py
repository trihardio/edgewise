"""Closing order queue, all days 2020-26. facts: does a bid-heavy close pay from the next open, and from the next day's average price? clock: the sooner Vote Book's own orders wait for it. rank: the queue as part of the neural score. queue2.py <table> <facts|clock|rank>"""
from eng import *
A_ = " ".join(sys.argv[1:]).split(); w, part = A_[0], A_[1]; s = D(w); T, N = s.T, s.N; z_ = np.load(ME / "data/q.npz"); Q, VW = z_["Q"], z_["VW"]; pool = np.array(s.g("pool")); O = np.asarray(s.a["O"], "float64"); O = pd.DataFrame(np.where(s.a["tr"] & (O > 0), O, np.nan)).ffill().to_numpy(); F = np.asarray(s.a["F"], "float64"); W = np.load(s.path / "W5i.npy").astype("float64"); y0 = s.at("2020-02-03"); YR = range(2020, 2027)
roll = lambda x, n: pd.DataFrame(x).rolling(n, min_periods=max(1, n * 3 // 5)).mean().to_numpy("float32")
if part == "facts":
    V = pd.DataFrame(VW).ffill(limit=3).to_numpy("float64"); v20 = np.asarray(s.a["v20"])
    def fact(X, U, h, P, step=1):
        r = np.full((T, N), np.nan); r[:T - 1 - h] = np.clip(P[1 + h:] / P[1:T - h] - 1, -.6, 1); o = {}
        for t in range(y0, T - 1 - h, step):
            u = np.flatnonzero(U[t] & np.isfinite(X[t]) & np.isfinite(r[t]))
            if len(u) >= 9: q = u[np.argsort(X[t, u], kind="stable")]; n = len(u) // 3; m = r[t, u].mean(); o[t] = (r[t, q[-n:]].mean() - m, r[t, q[:n]].mean() - m)
        x = pd.DataFrame(o, index=["bid", "offer"]).T; d_ = x.bid - x.offer; b = d_.groupby(np.array(d_.index) // max(h, step)).mean(); y = d_.groupby(s.yr[d_.index]).mean() * 100
        return f"{100 * d_.mean():+.2f}% t {b.mean() / b.std() * len(b) ** .5:+5.1f} | bid-heavy {100 * x.bid.mean():+.2f} offer-heavy {100 * x.offer.mean():+.2f} against all | " + " ".join(f"{y.get(Y, np.nan):+.1f}" for Y in YR)
    US = {"liquid": pool, "over Rp 20 bn a day": pool & (v20 > 2e10), "wanted": W > 0}
    for h in (1, 2, 5, 10, 20):
        for pn, P in (("open", O), ("day average", V)):
            for un, U in US.items(): print(f"queue today, {pn} to {pn}, {h:2d} sessions, {un:20s}: " + fact(Q, U, h, P), flush=True)
    for n in (5, 20):
        X = roll(Q, n)
        for h in (5, 20, 60): print(f"mean queue of {n} days, day average, {h} sessions, liquid: " + fact(X, pool, h, V, 5)); print(f"mean queue of {n} days, day average, {h} sessions, wanted: " + fact(X, W > 0, h, V, 5), flush=True)
    trials("queue facts", 42, "closing order queue as a fact, open and day-average fills")
if part == "clock":
    def wait(gb, gs, n):
        H = W.copy(); cb, cs = np.zeros(N, int), np.zeros(N, int); h = W[y0].copy()
        for t in range(y0 + 1, T):
            x = W[t]; up, dn = x > h + .01, x < h - .01; okb = ~up | gb[t] | (cb >= n); oks = ~dn | gs[t] | (cs >= n); cb = np.where(okb, 0, cb + 1); cs = np.where(oks, 0, cs + 1); h = np.where((up & ~okb) | (dn & ~oks), h, x); H[t] = h
        return H / np.maximum(H.sum(1), 1)[:, None]
    al = np.ones((T, N), bool); rng = np.random.default_rng(3)
    for fill in ("open", "day average"):
        if fill != "open": s.a["O"] = arr(np.where(np.isfinite(VW), VW, s.a["O"]), "float32"); s.m.O = s.a["O"].ctypes.data
        acc = lambda X: s.account(X, band=.03)["ret"]; base = acc(W); line(f"sooner Vote Book, band 3%, filled at the {fill}", base, None, "2020-03"); R = {"none": base}
        for a in (-.5, 0, .5):
            with np.errstate(invalid="ignore"): gb, gs = ~(Q <= a), ~(Q >= a)
            for n in (1, 3, 5):
                o = []
                for nm, g in (("buys", (gb, al)), ("sales", (al, gs)), ("both", (gb, gs))): R[a, n, nm] = acc(wait(*g, n)); o.append(f"{nm} {st(R[a, n, nm], base, '2020-03')['dsh']:+.2f}")
                pb, ps = float(gb[y0:][W[y0:] > 0].mean()), float(gs[y0:][W[y0:] > 0].mean()); z = [st(acc(wait(rng.random((T, N)) < pb, rng.random((T, N)) < ps, n)), base, "2020-03")["dsh"] for _ in range(4)]; print(f"  queue against {a:+.1f}, wait at most {n}: " + ", ".join(o) + f" | random waits, both {np.mean(z):+.2f}, best {max(z):+.2f}", flush=True)
        ks = list(R); c = pd.concat([R[max(ks, key=lambda q: st(R[q]["2020-03":str(Y - 1)], None, "2020-03")["sh"])][str(Y)] for Y in range(2022, 2027)]); line("  chosen each January from 2022", c, base, "2022"); line("  average of all", sum(R[k] for k in ks[1:]) / (len(ks) - 1), base, "2020-03")
    trials(f"queue clock {w}", 54, "orders of the sooner Vote Book wait for the closing queue")
if part == "rank":
    s.rate = np.zeros(T); smp = np.array(s.a["smp"]); net = np.where(pool, s.g("net"), np.nan); sc = .75 * net + .25 * smp; pct = lambda X: pd.DataFrame(np.where(pool, X, np.nan)).rank(axis=1, pct=True).to_numpy("float32"); a0 = "2020-03-02"; rng = np.random.default_rng(4)
    def book(x, K, gate, cx=1.): rk = ranks(x, np.isfinite(x)); tp = order(x, pool, K); return [s.weekly(rk, tp, K, 4 * K, gate=gate, off=p, a=a0, cx=cx)["ret"][a0:] for p in range(5)]
    B = {(K, g): book(sc, K, g) for K, g in ((3, 0), (10, 2))}; f = lambda R_, B_: (np.mean([st(x, None, a0)["cagr"] for x in R_]), np.mean([st(x, None, a0)["sh"] for x in R_]), np.mean([st(x, y, a0)["dsh"] for x, y in zip(R_, B_)]), sum(st(x, y, a0)["dsh"] > 0 for x, y in zip(R_, B_)))
    for n in (1, 5, 20):
        q = np.nan_to_num(pct(roll(Q, n)), nan=.5)
        for kg, b in B.items():
            for lam in (.1, .25, .5): r = f(book(sc + lam * q, *kg), b); p = [f(book(sc + lam * q[:, rng.permutation(N)], *kg), b)[2] for _ in range(4)]; print(f"queue {n:2d} days, weight {lam}, {kg[0]} names: {r[0]:.1f}% Sh {r[1]:.2f}, gain {r[2]:+.2f} on {r[3]}/5 weekdays; another stock's queue {np.mean(p):+.2f} best {max(p):+.2f} (base {f(b, b)[0]:.1f}% {f(b, b)[1]:.2f})", flush=True)
        for K in (10, 20): r = book(np.where(pool, q, np.nan), K, 0); print(f"queue {n:2d} days alone, {K} names: {np.mean([st(x, None, a0)['cagr'] for x in r]):.1f}% a year, Sh {np.mean([st(x, None, a0)['sh'] for x in r]):.2f}")
    trials(f"queue rank {w}", 24, "closing queue in the neural ranking and alone")
if part == "fills":
    C = np.asarray(s.a["C"], "float64"); K = s.a["O"]; Qy = np.vstack([np.full(N, np.nan), Q[:-1]]); AV = np.where(np.isfinite(VW), VW, K); CL = np.where(np.isfinite(C), C, K); rng = np.random.default_rng(6)
    def run(P, X, b): s.a["O"] = arr(P, "float32"); s.m.O = s.a["O"].ctypes.data; r = s.account(X, band=b)["ret"]; s.a["O"] = K; s.m.O = K.ctypes.data; return r
    for nm, X, b in (("as it runs", np.load(s.path / "W5h.npy").astype("float64") if (s.path / "W5h.npy").exists() else np.load(s.path / "W5.npy").astype("float64"), .01), ("sooner, band 3%", W, .03)):
        h = s.account(X, band=b, H=True)["H"]; buy = np.zeros((T, N), bool); buy[1:] = X[:-1] > h[:-1]; hot = lambda q, a: np.where(buy, q > a, q < -a); base = run(K, X, b); print(f"== {nm}"); line("all at the open", base, None, "2020-02"); line("all at the day's average", run(AV, X, b), base, "2020-02"); line("all at the close", run(CL, X, b), base, "2020-02")
        with np.errstate(invalid="ignore"):
            for a in (-.5, 0, .5):
                for late, L_ in (("average", AV), ("close", CL)):
                    r = run(np.where(hot(Qy, a), K, L_), X, b); z = []
                    for _ in range(6): p = rng.permutation(N); z.append(st(run(np.where(hot(Qy[:, p], a), K, L_), X, b), base, "2020-02")["dsh"])
                    v = line(f"queue on our side by {a:+.1f}: open, else {late}", r, base, "2020-02"); print(f"      the other way round {st(run(np.where(hot(Qy, a), L_, K), X, b), base, '2020-02')['dsh']:+.2f}; another stock's queue {np.mean(z):+.2f}, best {max(z):+.2f}", flush=True)
    trials(f"queue fills {w}", 32, "open, day average or close by the closing queue of the evening before")
