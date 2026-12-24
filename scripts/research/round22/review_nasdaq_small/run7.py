"""Audit of the prices behind the purchases; dead companies weighted to their true share; luck on the repaired book."""
from run6 import *
F = H.parents[1] / "round19/us_factory/data"; what = sys.argv[1]
if what == "audit":
    c = duckdb.connect(); c.execute("set memory_limit='600MB'; set threads=2"); z = np.load(F / "meta.npz"); YS = z["YS"].astype(str); b = pd.read_parquet(W / "bought.parquet"); b = b[b.src == 1].copy(); b["sym"] = YS[b.j]; b["n"] = np.arange(len(b)); c.register("s", pd.DataFrame({"sym": b.sym.unique()}))
    f = c.execute(f"select s.sym, f.s d, median(f.p) p from '{F}/ftd.parquet' f join s on regexp_replace(f.sym,'[^A-Z]','','g')=regexp_replace(s.sym,'[^A-Z]','','g') where f.s>='2015-12-01' group by 1,2").df(); f["i"] = np.searchsorted(days, f.d.values.astype("datetime64[D]")) - 1
    y = c.execute(f"select s.sym, y.d, y.c, y.v from '{F}/yh.parquet' y join s using(sym) where y.d>='2015-12-01'").df(); y["i"] = np.searchsorted(days, y.d.values.astype("datetime64[D]")); m = f.merge(y, on=["sym", "i"]); m["q"] = m.p / m.c; G = {k: (x.i.values, x.q.values) for k, x in m.sort_values("i").groupby("sym")}; V = {(s, i): (cl, v) for s, i, cl, v in zip(y.sym, y.i, y.c, y.v)}
    o = []
    for r in b.itertuples():
        g = G.get(r.sym); ya, yb = V.get((r.sym, r.a)), V.get((r.sym, min(r.b, T - 1))); raw = yb[0] / ya[0] - 1 if ya and yb else np.nan; ra = rb = np.nan
        if g is not None:
            for t_, nm_ in ((r.a, "a"), (r.b, "b")):
                k = np.argmin(np.abs(g[0] - t_));
                if abs(g[0][k] - t_) <= 10:
                    if nm_ == "a": ra = g[1][k]
                    else: rb = g[1][k]
        o.append((raw, ra, rb, ya[1] if ya else np.nan, ya[1] * ya[0] if ya else np.nan))
    b[["raw", "ra", "rb", "vol", "dvol"]] = o; b["net"] = (1 + b.raw) * (1 - b.hs - .0005) ** 2 - 1; print("purchases, Yahoo names", len(b), "price on both days found", b.raw.notna().sum(), "| my book minus raw closes, points: median %.3f, over 2 points apart %d" % (100 * (b.r - b.net).median(), ((b.r - b.net).abs() > .02).sum()))
    ok_ = b.ra.notna() & b.rb.notna(); d = (b.rb / b.ra)[ok_]; print("checked against SEC prints", ok_.sum(), "same scale at both ends within 3%%: %.3f" % ((d - 1).abs() < .03).mean()); w = b[ok_][(d - 1).abs() >= .03]; print(w[["sym", "a", "b", "r", "ra", "rb"]].round(3).head(15).to_string()); print("no volume on the purchase day", (b.vol <= 0).sum(), "| a $5,000 order over 2%% of that day's dollar volume: %.3f, over 10%%: %.3f" % ((5000 / b.dvol > .02).mean(), (5000 / b.dvol > .1).mean()))
    top = b.sort_values("r", ascending=False).head(12); print(top.assign(day=days[top.a])[["sym", "day", "r", "raw", "ra", "rb", "dv"]].round(2).to_string()); sys.exit()
t = pd.read_parquet(W / "t6.parquet"); sc = t.sc.values
if what == "weight":
    TOT = {2013: 1734, 2014: 1735, 2015: 1687, 2016: 1489, 2017: 1225, 2018: 1142, 2019: 815, 2020: 843, 2021: 898, 2022: 605, 2023: 332, 2024: 165, 2025: 177, 2026: 136}; HAVE = {k: ((e.kind == "sec") & (e.y == k)).sum() for k in TOT}; R1 = []
    for sd in range(10):
        rng = np.random.default_rng(sd); s = np.flatnonzero((t.kind == "sec") & (t.y >= 2015)); x = np.array([TOT[y] / HAVE[y] - 1 for y in t.y.values[s]]); n = np.floor(x).astype(int) + (rng.random(len(s)) < x % 1); q = [t] + [t.iloc[s[n > g]].assign(j=lambda v: v.j + 100000 * (g + 1)) for g in range(n.max())]; u = pd.concat(q).sort_values("k", kind="stable").reset_index(drop=True); a, b = grids(u, u.sc.values); r, _ = roll(a); h, _ = roll(a, B2=b); R1.append((st(r)["cagr"], st(h)["cagr"], st(h)["sh"], st(h)["dd"]))
    print("dead companies weighted to their true share, 10 draws: plain, hedged, hedged Sharpe, fall", np.mean(R1, 0).round(2), "range hedged", np.min(R1, 0)[1].round(1), np.max(R1, 0)[1].round(1), "share of the dead in jumps 2016-23 %.2f" % (u[u.y.between(2016, 2023)].kind == "sec").mean())
if what in ("shuffle", "random"):
    o = []
    al = e[ok & (e.jump <= J5) & e.kind.isin(["real", "sec"])]; mo = days[t.k.values].astype("datetime64[M]"); am = days[al.k.values].astype("datetime64[M]"); need = pd.Series(mo).value_counts(); idx = pd.Series(np.arange(len(al))).groupby(am).apply(np.array).to_dict()
    for sd in range(15):
        rng = np.random.default_rng(100 + sd)
        if what == "shuffle": s = pd.Series(sc).groupby(mo).transform(lambda v: rng.permutation(v.values)).values; a, b = grids(t, s)
        else:
            p = np.concatenate([rng.choice(idx[pd.Timestamp(m)], min(n, len(idx[pd.Timestamp(m)])), replace=False) for m, n in need.items() if pd.Timestamp(m) in idx]); u = al.iloc[p].sort_values("k", kind="stable").reset_index(drop=True); u["jump"] = rng.choice(t.jump.values, len(u)); a, b = grids(u, rng.random(len(u)))
        r, _ = roll(a); h, _ = roll(a, B2=b); o.append((st(r)["cagr"], st(h)["cagr"], st(h)["sh"]))
    print(what, "15 runs: plain mean %.1f best %.1f | hedged mean %.1f best %.1f, best Sharpe %.2f" % (np.mean(o, 0)[0], np.max(o, 0)[0], np.mean(o, 0)[1], np.max(o, 0)[1], np.max(o, 0)[2]))
