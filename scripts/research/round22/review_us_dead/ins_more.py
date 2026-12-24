"""Insider Scorecard: harsher bounds, what moves the 2024-26 window (scores or events), how much a refit alone moves it; and the health of the snapshots by year."""
from ins_eve import *
print("\n#### more")
d = xn.dead & xn.ok & (xn[["q3", "q5", "q10"]].max(axis=1) >= .9); so = d & (xn.src == 0) & (xn.snap <= 0); mm = lambda m, h: float((xn.loc[m, f"t{h}"] - 2 * xn.loc[m, "cM"]).clip(-1, 1).mean()); print("dead picks with SEC prints only, after costs, by holding time", {h: round(100 * mm(so, h), 2) for h in (3, 5, 10)}, "n", so.sum(), "| all dead events", {h: round(100 * mm(xn.dead & xn.ok, h), 2) for h in (3, 5, 10)})
for tag, ls in (("SEC-only dead picks' average", min(np.log1p(mm(so, h)) / h for h in (3, 5, 10))), ("minus 5% a purchase", np.log(.95) / 5)):
    w = np.mean([weighted(s, np.expm1(ls))[0] for s in range(3)], 0); show(f"missing ones lose: {tag} ({100 * ls:.2f}% a session)", w, **K13); show("   2024-26 window", w, **K24)
# the window: new scores on the lab's events, old scores on the new paths, dead left out
key = set(zip(xo.j, xo.k)); inold = np.array([(a, b) in key for a, b in zip(xn.j, xn.k)])
for nm, keep in (("new scores, only events the lab had", inold), ("new scores, no SEC-priced", (xn.src == 1).values), ("new scores, no dead at all", ~xn.dead.values)): q = xn.copy(); q["ok"] &= keep; r = bk(Rn, q); show(nm, r, **K13); show("   window", r, **K24)
# a refit alone: ridge trained on random 80% of the companies
F = np.load(W / "insF_new.npy").astype("f8"); y0 = np.array([np.flatnonzero(yr == y)[0] for y in range(2013, 2027)]); full, win = [], []
for sd in range(8):
    g = np.random.default_rng(sd); keepj = g.random(N) < .8; q = xn.copy()
    for h in (3, 5, 10):
        t = (xn[f"a{h}"].clip(-.3, .5) - 2 * xn.cA).values; o = np.full(len(xn), np.nan)
        for Y, s in zip(range(2013, 2027), y0): tr = ((xn[f"x{h}"] < s) & (xn[f"x{h}"] > 0)).values & np.isfinite(t) & keepj[xn.j.values]; te = (xn.y == Y).values; mu, sg = F[tr].mean(0), F[tr].std(0) + 1e-9; Z = (F[tr] - mu) / sg; b = np.linalg.solve(Z.T @ Z + .02 * len(Z) * np.eye(Z.shape[1]), Z.T @ (t[tr] - t[tr].mean())); pt = np.sort(Z @ b); o[te] = np.searchsorted(pt, (F[te] - mu) / sg @ b) / len(pt)
        q[f"q{h}"] = o
    r = bk(Rn, q); full.append(stats(r, **K13)["cagr"]); win.append(stats(r, **K24)["cagr"])
print("refit on a random four fifths of the companies, 8 times: 2013-26 %.1f to %.1f, mean %.1f | window %.1f to %.1f, mean %.1f" % (min(full), max(full), np.mean(full), min(win), max(win), np.mean(win)))
print("\n#### snapshots by year: flat bars, moves over 50% a day, zero volume")
for w in ("hsmd", "wiki", "sm2020", "sm2022"):
    s = pd.read_parquet(W / f"snap_{w}.parquet"); s["y"] = s.d.dt.year; s["ret"] = s.c / s.groupby("s").c.shift(1) - 1; g = s.groupby("y"); print(w, pd.DataFrame(dict(names=g.s.nunique(), flat=((s.o == s.h) & (s.h == s.l) & (s.l == s.c)).groupby(s.y).mean().round(3), jump=(s.ret.abs() > .5).groupby(s.y).mean().round(4), novol=(s.v <= 0).groupby(s.y).mean().round(3))).T.to_string())
q = np.load(W / "p2.npz"); u = q["src2"] > 0; print("agreement with SEC prints, share of moves within 2%: quantiles 5, 25, 50%", np.nanquantile(q["agree"][u], [.05, .25, .5]).round(3))
