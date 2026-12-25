from f1 import *; import pickle
R, E = load(); C = choice(R, E); C2 = choice(R, E, 2.); a = rows_of(E, C); s = simple_rows(E); print({Y: (c[0], [VER[q] for q in c[1]][:2]) for Y, c in C.items() if Y in (2016, 2021, 2026)}, len(a), len(s)); keep = {}
for nm, rows in (("blend", a), ("simple", s)):
    for cost in (1., 2.):
        r, v, tu, tc, log = one(R, E, rows, cost); h, H = january(r, v, cost=cost); show(f"{nm} x{cost:.0f} live, IWM short [cost {100*tc[M_].mean()*252:.1f} t/o {tu[M_].mean()*252:.1f}]", h); base_ = h; keep[f"{nm}|{cost:.0f}|live"] = h; HC = H
        if cost == 1: print("   hedge picks", {Y: FORMS[c] for Y, c in H.items()}, "invested", round(v[M_].mean(), 2), "picks sold", len(log))
        for sl in (.5, .25, 0.):
            r2, v2, _, tc2, log2 = one(R, E, rows, cost, sale=sl); h2 = with_choice(r2, v2, HC, cost=cost); show(f"   sale pays {sl:g} of the half-spread [cost {100*tc2[M_].mean()*252:.1f}]", h2); diff("v live", h2, base_); keep[f"{nm}|{cost:.0f}|{sl:g}"] = h2; keep[f"{nm}|{cost:.0f}|{sl:g}|rv"] = np.array([r2, v2])
        keep[f"{nm}|{cost:.0f}|1|rv"] = np.array([r, v]); pickle.dump(HC, open(ME / f"data/hc_{nm}_{cost:.0f}.pkl", "wb"))
np.savez(ME / "data/f2.npz", **keep); pickle.dump((C, C2, a, s), open(ME / "data/f2.pkl", "wb"))
b5 = one(R, E, rows_of(E, C2), 2.); h, _ = january(b5[0], b5[1], cost=2.); show("blend chosen again at 2x, live", h)
lab = pd.read_csv(ME.parent / "costs_stocks/returns_filing_drift_cheaper.csv", parse_dates=["date"]).set_index("date")["ret"].reindex(pd.DatetimeIndex(days)).fillna(0).values; show("lab's file", lab); print("corr with my quarter-lost, IWM short", np.corrcoef(lab[M_], keep["blend|1|0.25"][M_])[0, 1])
