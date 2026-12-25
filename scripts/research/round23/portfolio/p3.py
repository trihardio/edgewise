"""Step 3: which moonshot, extra books on top of the new accounts, harder cases, January's choice between old and new forms, paid evening-out. Memecoins at 1% a side."""
import sys; from base23 import *
part = sys.argv[1]; rd = lambda p: M.day(pd.read_csv(R23 / p)); flat = lambda s, c: s - max(0, np.log1p(s).mean() * 365 - np.log1p(c / 100)) / 365
rec = rd("review_idx_weak/returns_recovery_all_rebuilt.csv"); fix = rd("review_wildcard/returns_fix_clock_as_coded.csv")
W = world(0, [("recovery", "id", rec, flat(rec, 12.9), .5, .157, "IDR")]); OLD = ["f_old", "l_old", "v_old", "t_old", "engineA", "fd_old"]; NEW = ["f_net", "l_net", "v_new", "t_new", "engineA", "desk_new"]
KS = ("plan", "lo", "hi", "bad", "half", "plan2", "bad2", "half2", "t_yr", "t_sr", "t_dd", "t_x2"); sh = lambda r: {k: float(r[k]) for k in KS if k in r}
if part == "moon":
    b = None
    for fc, k in ((1., .5), (1.5, .5), (2., .6), (2.25, .7), (2.5, .75), (3., .9), (4., 1.)):
        for fu in (1., 1.25):
            V = put_day(*W, NEW, C40, fc, fu); c = STATE["cut"]; r = row(V, "", NEW + ["dayh"], C40, fc, fu, "net", k); w, m = r["w"], r["m"]; print(f"coins {fc} US {fu} kept on exchanges {k} total {w.drop('dayh').sum():.2f}", sh(r), "wmbad", float(r["wmbad"]), "half the edge", {a: float(v) for a, v in forward(V[3], V[2], w, m, fu, "half", N=8000, keep=k, bill=.036, shock=SHOCK * fc, up=UP * fc).items() if a in ("yr", "dd_bad", "half")}, "cut", c, flush=True); OVER.clear()
if part == "extra":
    for a in ("steady", "aggressive"):
        cap, fc, fu = ACC[a]; V = put_day(*W, NEW, cap, fc, fu); base = row(V, "new account", NEW + ["dayh"], cap, fc, fu, "net", KEEP[a]); print(a, sh(base))
        def go(n, menu, V=V): r = row(V, n, menu, cap, fc, fu, "net", KEEP[a]); g = gain(r["x"], base["x"]); print(a, n, sh(r), "added", add(r, base), "2x", float(add(r, base, True)), g, flush=True)
        go("Recovery Leaders as a third IDX book", NEW + ["dayh", "recovery"]); go("Recovery for Three", ["recovery" if n == "t_new" else n for n in NEW] + ["dayh"])
        for size in (1., 2.):                          # Fix Clock: flat most of the day, so on margin like the day half; planned against zero, h 0.5
            R, R2, T, D = (z.copy() for z in V); n = "fixc"; M.PL[n] = "us"; M.G[n] = 0.; M.WHEN[n] = "now"; M.ALL[n] = (None, "us", 0, .5, None, 0, None, "USD", "now"); M.NAMES.append(n) if n not in M.NAMES else 0; z = fix.reindex(R.index); i = (R.index >= fix.index[0]) & (R.index <= END); z[i] = z[i].fillna(0); R[n] = z; R2[n] = z - (.0208 + .001) / 365 * i
            t = M.plan(R, [n]).loc[n].copy(); r = R.loc[:END, n].dropna(); y = r["2022":]; mu = min(r.mean(), y.mean()) * 365; t["mean"], t["a"], t["b"] = mu, mu * t.years / (t.years + 2) * .5, r.mean() * 365 - 1.75 * t.vol / t.years ** .5; t["plan"] = min(t.a, t.b); t["x2"] = .0218; T.loc[n] = t.reindex(T.columns); D[n] = M.dense(R, [n])[n]; OVER[n] = size; go(f"Fix Clock on margin, {size:.0f}x the US money (plan {100*t.plan:.2f}% a year of its size)", NEW + ["dayh", n], (R, R2, T, D)); OVER.pop(n)
        go("Session Reports left out", [("desk_nosess" if n == "desk_new" else n) for n in NEW] + ["dayh"]); OVER.clear()
if part == "hard":
    for a, (cap, fc, fu) in ACC.items():
        V = put_day(*W, NEW, cap, fc, fu); R, R2, T, D = V; menu = NEW + ["dayh"]; w, m = M.alloc(R, 2027, menu, cap, fc, fu)
        def f(n, T=T, shock=SHOCK * fc, up=UP * fc, case="plan", keep=KEEP[a], **k): z = pd.DataFrame([forward(D, T, w, m, fu, case, N=5000, seed=s, keep=keep, bill=.036, shock=shock, up=up, **k) for s in SEEDS]).mean(); print(a, n, f"{z.yr:.1f} / {z.dd_bad:.0f} / {z.half:.1f}", flush=True)
        def P(**k): t = T.copy(); [t.__setitem__("plan", t["plan"].where(t.index != n, v)) for n, v in k.items()]; return t
        f("planned"); f("half the edge", case="half"); f("double costs", drag=T.x2); f("coin crash every 5 years", crash=.2); f("every coin crash starts March 2020", joint=1.); f("coin crash 1.5 times as bad", shock=SHOCK * fc * 1.5); f("exchange fails 4% a year", fail=.04)
        f("Flow earns nothing", P(f_net=0)); f("US Desk earns cash only", P(desk_new=CASH)); f("day half earns nothing", P(dayh=0)); f("desk cash only and day half nothing", P(desk_new=CASH, dayh=0)); f("day half and desk plan only half of planned", P(dayh=T.plan["dayh"] / 2, desk_new=CASH + (T.plan["desk_new"] - CASH) / 2))
        Q = R.copy()
        for n in w.index: y = R.loc[:END, n].dropna(); g = (1 + y).groupby(y.index.year).prod(); Q.loc[Q.index.year == g.idxmax(), n] = np.nan
        t = M.plan(Q, list(w.index)); t["x2"] = 0.; d = Q.loc[:END, "dayh"].dropna(); mu = min(d.mean(), d["2022":].mean()) * 365; t.loc["dayh", "plan"] = min(mu * (len(d) / 365) / (len(d) / 365 + 2) * .6, d.mean() * 365 - 1.75 * t.vol["dayh"] / (len(d) / 365) ** .5); f("each book without its best year", t); OVER.clear()
if part == "roll":
    R, R2, T, D = W; pairs = [(("f_old", "f_net"), ("l_old", "l_net")), (("v_old", "v_new"),), (("t_old", "t_new"),), (("fd_old", "desk_new"),)]
    for a, (cap, fc, fu) in ACC.items():
        fu = 1.; menus = {}
        for y in range(2022, 2027):
            h = R[:f"{y-1}-12-31"]; mn = ["engineA"]
            for p in pairs: s = [h[p[0][k]].dropna().mean() / h[p[0][k]].dropna().std() if h[p[0][k]].notna().sum() > 180 else -k for k in (0, 1)]; mn += [q[int(s[1] > s[0])] for q in p]
            menus[y] = mn
        V = put_day(*W, NEW, cap, fc, fu); o = chain(V[0], OLD, cap, fc, fu); n = chain(V[0], NEW, cap, fc, fu); c = chain(V[0], menus, cap, fc, fu); nd = chain(V[0], NEW + ["dayh"], cap, fc, fu); cd = chain(V[0], {y: k + ["dayh"] for y, k in menus.items()}, cap, fc, fu)
        print(a, "old", summ(o), "\n new", summ(n), "\n picked each January", summ(c), "\n new + day half", summ(nd), "\n picked + day half", summ(cd), gain(cd, o), "\n 2023-26 only", gain(nd["2023":], o["2023":]), "2026 only", summ(nd["2026":])["yr"], summ(o["2026":])["yr"])
        if a == "steady": print({y: [k for k in v if k.endswith("_old")] for y, v in menus.items()})
        OVER.pop("dayh"); mo = M.monthly(V[0], NEW, cap, fc, fu); print("  paid monthly evening-out instead of free daily", summ(mo)["yr"], "against", summ(n)["yr"]); OVER.clear()
        for s in (-1, 1): Z = R.copy(); Z[["v_new", "t_new"]] = Z[["v_new", "t_new"]].shift(s); Z["desk_new"] = Z["desk_new"].shift(-s); print("  IDX", s, "day, US the other way", summ(chain(Z, NEW, cap, fc, fu))["yr"], summ(chain(Z, NEW, cap, fc, fu))["dd"])
    b6 = R.loc["2022":END, NEW]; print("weekly correlations since July 2024\n", R.loc["2024-07-01":END, NEW].assign(dayh=V[0]["dayh"]).resample("W").sum().corr().round(2).to_string())
