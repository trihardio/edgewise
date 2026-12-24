"""Do picks aimed at 5 or 10 sessions pay for those horizons? The four learned scores refitted each January on f5 or f10 instead of f20 (facts and settings unchanged), then the same rank form.
   short.py walk 5 | walk 10 -> data/ml2_h5.parquet, ml2_h10.parquet;  short.py judge"""
import sys; arg = sys.argv[1:]
if arg[0] == "walk":
    from lean import *
    h = int(arg[1]); u, X = rows(); g = pd.read_parquet(D / "uni.parquet", columns=["i", "j", "year", f"f{h}"]); g = g[g.year >= 2010].reset_index(drop=True); assert (g.i == u.i).all() and (g.j == u.j).all()
    u["f20"] = g[f"f{h}"].to_numpy(); Y4 = goals(u); ok = u.f20.notna().to_numpy(); i = u.i.to_numpy(); o = {k: np.full(len(u), np.nan, "float32") for k in Y4}
    for Y in range(2012, 2027):
        a, b = days.searchsorted(pd.Timestamp(Y, 1, 1)), days.searchsorted(pd.Timestamp(Y + 1, 1, 1)); tr = np.flatnonzero(ok & (i < a - h - 2) & (i % 3 == 0)); te = np.flatnonzero((i >= a) & (i < b))
        for k, (ob, y) in Y4.items(): o[k][te] = sum(fit(X, y, ob, tr, sd).predict(X.iloc[te], raw_score=True) for sd in range(2)) / 2
    u[["i", "j"]].assign(**o).dropna().to_parquet(D / f"ml2_h{h}.parquet"); print("done", h, len(u))
else:
    sys.argv = ["final.py", "order"]
    from final import *
    rows = []; big = L & (nz(M["v20"]) >= 5e9)
    for h in (5, 10):
        m = pd.read_parquet(D / f"ml2_h{h}.parquet"); S = {q: pr(np.where(L, dense(m, q), np.nan)) for q in ("ret", "top", "rank", "up")}; keep = {q: SC[q] for q in S}; SC.update(S); s6 = six()[1]; s4 = six(ks=SIX[2:])[1]; SC.update(keep)
        both = np.where(L & np.isfinite(NEW), nz(s6) + nz(NEW), np.nan)
        for H in (5, 10, 20):
            a = res(APP, M[f"f{H}"])
            for n, sc_, msk in ((f"aimed at {h}: six", s6, L), (f"aimed at {h}: learned four", s4, L), (f"aimed at {h}: six, over Rp 5 bn", s6, big), (f"aimed at {h} plus aimed at 20", both, L)): rows.append(row(n, top(sc_, msk), H, a))
    for H in (5, 10, 20): a = res(APP, M[f"f{H}"]); rows.append(row("aimed at 20 (the new rank)", top(NEW, L), H, a)); rows.append(row("app", APP, H, a))
    r = pd.DataFrame(rows).sort_values(["h", "mean"], ascending=[True, False]); r.to_csv(D / "short.csv", index=False)
    for q in r.itertuples(): print(f"{q.name:36} h{q.h} mean {q.mean:+.2f} med {q.med:+.2f} up {q.up:.1f} t {q.t:.1f} over app {q.vs_old:+.2f} t {q.t_old:.1f} years up {q.years_up}")
