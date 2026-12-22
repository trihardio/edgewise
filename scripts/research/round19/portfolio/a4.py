from acct import *
R = load(); 
for mn, menu in (("FULL", FULL), ("HOT", HOT)):
    w, m = weights(R, 2027, menu); c = w[PL[w.index] == "cr"] / m["cr"]; x = R["2022":END][c.index].fillna(0) @ c; s = stat(x); print(mn, "crypto place at 1x", {k: round(float(v), 2) for k, v in s.items()}, "peak gross", round(float((c * K[c.index]).sum()), 2)); print("  worst days", {str(d.date()): round(100 * v, 1) for d, v in x.nsmallest(5).items()})
    for d in ("2025-10-10", "2025-10-11"): print("  ", d, (100 * R.loc[d, c.index]).round(1).to_dict())
    for p in ("id", "us"): q = w[PL[w.index] == p] / m[p]; y = R["2022":END][q.index].fillna(0) @ q; print("  ", p, {k: round(float(v), 2) for k, v in stat(y).items()}, "worst day", round(100 * y.min(), 1))
f = R["2022":END][FULL].fillna(0).rolling(5).sum().corr(); print(f[["flow2","listing2","picker","venue","bounce"]].loc[["flow2","listing2","picker","venue","bounce","rotcore","volopt"]].round(2))
