"""Claims 1 and 2 against the lab's file and against every fault I can think of. Everything through my own engine."""
from lib import *
w = np.load(H / "data/w.npz"); bad, on = w["bad"], w["on"]; W = {q: w[q].astype(float) for q in ("B", "G", "O", "BG", "Gx")}; LAB = H.parent / "coin_books_2"
S = {"thirds": (W["B"] + W["G"] + W["O"]) / 3, "two": (W["BG"] + W["Gx"]) / 2}; T0 = pd.Timestamp("2024-07-01"); s0 = days.get_loc(pd.Timestamp("2024-04-01")); part = sys.argv[1]
s_ = lambda d: f"{d['cagr']}/{d['sharpe']}/{d['dd']} {d['yr']} nobest {d['nobest']}"
def rb(X, **kw): return roll_band(X, **kw)[0]
def gain(x, base): y = x * base.std() / x.std() - base; return f"equal risk {36500 * y.mean():+.1f} points a year, t {y.mean() / y.std() * len(y) ** .5:.1f}"
if part == "compare":
    live = account(W["BG"], 0, s0=s0)[T0:]; print("live lean as it trades (mine)", s_(stat(live)))
    for key, f in (("thirds", "lean_all_exchanges"), ("two", "lean_two_accounts_in_one")):
        L = pd.read_csv(LAB / f"returns_{f}.csv", index_col=0, parse_dates=True).ret; X = ban(S[key], bad); x = rb(X); d = (x - L).dropna(); print(f"\n== {key}: lab {s_(stat(L))} | mine {s_(stat(x))} | corr {x.corr(L):.3f}, by year", {y: round(float(g.corr(L)), 3) for y, g in x.groupby(x.index.year)})
        print("   days", L.index[0].date(), L.index[-1].date(), len(L), "| largest gaps", [(str(i.date()), round(100 * v, 1)) for i, v in d[d.abs().nlargest(4).index].items()], "|", gain(x, live))
        print("   green days/weeks/months", [round(100 * float((q > 0).mean())) for q in (x, x.resample("W").sum(), x.resample("ME").sum())], "worst day", round(100 * x.min(), 1), "Q4 2026", round(100 * float((1 + x["2026-10":]).prod() - 1), 1), "without best 10 days", stat(x.drop(x.nlargest(10).index))["cagr"])
        b2, tu, gr, p = account(X, .001, s0=s0, detail=True); i = days.get_loc(T0); px = p[i:n - 1]; print("   band 0.1%: turnover a day", round(float(tu[T0:].mean()), 3), "gross", round(float(gr[T0:].mean()), 2), "max", round(float(gr[T0:].max()), 2))
        c = px.sum(0); o = np.argsort(-c); print("   best coins", [(C[j], round(100 * c[j], 1)) for j in o[:10]], "total", round(100 * c.sum(), 1), "worst", [(C[j], round(100 * c[j], 1)) for j in o[-3:]])
        for m in (3, 10): Y = S[key].copy(); Y[:, o[:m]] = 0; print(f"   without its {m} best coins", s_(stat(rb(ban(Y, bad)))))
        for nm, kw in (("2x costs", dict(cost=2.)), ("3x costs", dict(cost=3.))): print("  ", nm, s_(stat(rb(X, **kw))))
        print("   a day late", s_(stat(rb(np.vstack([X[:1] * 0, X[:-1]])))))
        for hh in (8, 12): r, can = prices(hour=hh); print(f"   traded at {hh}:00 (funding kept)", s_(stat(rb(X, r=r, can=can))))
        cw = COST * 0 + np.where(COST > .005, .0033, COST); import lib; old = lib.COST; lib.COST = cw; print("   memecoins at 0.33% a side", s_(stat(rb(X)))); lib.COST = old
if part == "design":
    pk = {2024: (1., 60, .10), 2025: (2., 30, .10), 2026: (1., 60, .10)}
    import json; cfg = json.loads((ROOT / "config/round21/coin_ban.json").read_text())["picks"]; print("yearly picks of the live list", cfg)
    fl = {}
    for y, c in cfg.items():
        try: g = flags(c["borrow"], int(c["days"]), c["jump"]); fl[int(y)] = g[0] | g[1]
        except Exception as e: print(y, repr(e)[:100])
    yb = np.zeros_like(bad)
    for y in (2024, 2025, 2026): yb[days.year == y] = fl[y][days.year == y]
    late = flags(late=2); late = late[0] | late[1]; f0 = flags()
    for key in S: print(key, "| list chosen each January:", s_(stat(rb(ban(S[key], yb)))), "| no list:", s_(stat(rb(S[key]))), "| 2 days later flags:", s_(stat(rb(ban(S[key], late)))), "| only unlock:", stat(rb(ban(S[key], f0[1])))["cagr"], "| only loan:", stat(rb(ban(S[key], f0[0])))["cagr"], flush=True)
    s1 = days.get_loc(pd.Timestamp("2023-10-15")); fg = facts("G"); hasO = np.isfinite(val("O_ttp").to_numpy()); hasB = np.isfinite(val("B_ttp").to_numpy()); hasG = np.isfinite(val("G_ttp").to_numpy())
    W["Ov"] = all243(facts("G", hasO), s1); print("Gate's ratios on coins that HAVE an OKX value", s_(stat(rb(ban(W["Ov"], bad)))), "| on coins OKX LISTED that day", s_(stat(rb(ban(W["Gx"], bad)))), "| on all", s_(stat(rb(ban(W["G"], bad)))))
    a = np.zeros(n, bool); a[days.get_loc(pd.Timestamp("2024-04-01")):n - 1] = True; m = M & CAN
    for nm, h_ in (("Binance", hasB), ("Gate", hasG), ("OKX", hasO), ("OKX among those it lists", hasO)):
        mm = m & on if "among" in nm else m; e = np.array([R1[t][mm[t] & h_[t]].mean() - R1[t][mm[t] & ~h_[t]].mean() if (mm[t] & ~h_[t]).any() and (mm[t] & h_[t]).any() else np.nan for t in np.flatnonzero(a)]); e = e[np.isfinite(e)]
        print(f"  having a {nm} value: members without {100 * float((mm & ~h_)[a].sum() / mm[a].sum()):.1f}%, return with minus without {1e4 * e.mean():+.1f} bp a day, t {e.mean() / e.std() * len(e) ** .5:.1f}")
    # every set of exchanges, and a choice each half year from the past
    fs = {e: facts(e) for e in "BGO"}; add = lambda *e: {q: rk(sum(fs[x][q] for x in e)) for q in fs["B"]}
    P = {"BG": W["BG"], "B": W["B"], "G": W["G"], "O": W["O"], "Gx": W["Gx"], "GO": all243(add("G", "O"), s1), "BGO": all243(add("B", "G", "O"), s1), "BO": all243(add("B", "O"), s1), "thirds": S["thirds"], "two": S["two"], "B+G halves": (W["B"] + W["G"]) / 2, "G+O halves": (W["G"] + W["O"]) / 2, "B+O halves": (W["B"] + W["O"]) / 2}
    np.savez_compressed(H / "data/w_sets.npz", **{q: v.astype("float32") for q, v in P.items()})
    V = pd.DataFrame({q: account(ban(v, bad), .001, s0=s0) for q, v in P.items()}); [print("  set", q, s_(stat(V[q][T0:]))) for q in V]; print("  average of the 13 sets", s_(stat(V[T0:].mean(axis=1))))
    pts = [t for t in pd.date_range(T0, days[-2], freq="MS") if t.month in (1, 7)]; out, pick = [], []
    for u, v in zip(pts, pts[1:] + [days[-1]]): p = V[V.index < u - pd.Timedelta(days=1)]; q = (p.mean() / p.std()).idxmax(); pick.append(q); out.append(V.loc[(V.index >= u) & (V.index < v), q])
    print("  set chosen each half year from the past", pick, s_(stat(pd.concat(out))))
if part == "luck":
    m = M & CAN; X = ban(S["thirds"], bad); i0 = days.get_loc(T0); x, tu, gr, p = account(X, .001, s0=s0, detail=True); x = x[T0:]; b = pd.Series(R1[:, C.index("BTCUSDT")] - F[:, C.index("BTCUSDT")], days)[x.index]; al = pd.Series([R1[t][m[t]].mean() for t in range(n)], days)[x.index]
    A = np.column_stack([np.ones(len(x)), b, al]); q = np.linalg.lstsq(A, x, rcond=None)[0]; res = x - A @ q; se = res.std() * np.sqrt(np.linalg.inv(A.T @ A)[0, 0]); print(f"exposure: beta bitcoin {q[1]:.2f}, average member coin {q[2]:.2f}, left over {36500 * q[0]:.1f} points a year, t {q[0] / se:.1f}")
    i = slice(i0, n - 1); h = X[i]; L, Sh = h.clip(0), h.clip(max=0); print("before costs, target weights, points: long price", round(100 * float((L * R1[i]).sum()), 1), "short price", round(100 * float((Sh * R1[i]).sum()), 1), "funding", round(-100 * float((h * F[i]).sum()), 1), "cost paid", round(100 * float((h * (R1[i] - F[i])).sum() - x.sum()), 1), "| funding by year", {y: round(-100 * float((X * F)[(days.year == y) & (days >= T0)][:].sum()), 1) for y in (2024, 2025, 2026)})
    rng = np.random.default_rng(5); z = []
    for _ in range(100):
        Y = np.zeros_like(X)
        for t in range(s0, n - 1):
            if (t - s0) % 5 == 0: pm = rng.permutation(k)
            j = np.flatnonzero(m[t]); Y[t, j[np.argsort(pm[j])]] = X[t, j]
        z.append(stat(account(Y, 0., cost=0., s0=s0)[T0:])["sharpe"])
    print("shuffled coins, no costs: Sharpe mean", round(np.mean(z), 2), "95%", round(np.quantile(z, .95), 2), "max", max(z), "| the book, no costs", stat(account(X, .001, cost=0., s0=s0)[T0:])["sharpe"])
    s1 = days.get_loc(pd.Timestamp("2023-01-01")); wb = all243(facts("B"), s1); np.save(H / "data/w_B2023.npy", wb.astype("float32")); y = account(wb, .001, s0=s1); print("Binance lean alone from January 2023 (before the lab's window), no list", s_(stat(y["2023-01-01":"2024-06-30"])))
    top = np.dstack(np.unravel_index(np.argsort(-np.abs(p[i]).ravel())[:14], p[i].shape))[0]; print("largest coin-days", [(str(days[i0 + a].date()), C[j], f"w {X[i0 + a, j]:+.3f}", f"r {100 * R1[i0 + a, j]:+.0f}%", round(100 * p[i0 + a, j], 1)) for a, j in top])
