"""6. Final corrected accounts with ranges by seed and colours, and which correction takes what."""
from corr import *
R = fix(panel()); R2 = fix(panel(True), True); r1 = lambda d: {k: round(v, 1) for k, v in d.items()}
for a in ACC:
    kp = KEEP[a]
    def g(menu, Z=R, day=1., keep=kp, read="net", **k): D = add_day(Z, menu, a)[0] if day else Z; return paths(D, menu, a, plan(D, menu, bool(day)), day, keep, read=read, **k)
    M = dict(NEW=NEW, flow=["f_c5"] + NEW[1:], lean=["f_c5", "l_c5"] + NEW[2:], size=["f_c", "l_c"] + NEW[2:], idx=["f_c", "l_c", "v_c", "t_c"] + NEW[4:], us=CNEW); print(f"\n== {a}: step by step from the lab to the corrected account (plan / bad fall / half, bills, netted):", {k: one(g(v)) for k, v in M.items()})
    D = add_day(R, CNEW, a)[0]; T = plan(D, CNEW, True); P = paths(D, CNEW, a, T, 1., kp, read="net", N=8000, colour=True); print("  FINAL", r1(P.mean()), "\n  half by seed", P.half.round(2).tolist(), "bad by seed", P.bad.round(1).tolist(), "yr by seed", P.yr.round(1).tolist())
    B = paths(R, COLD, a, plan(R, COLD), 0., 1., read="fixed", N=8000, colour=True); print("  ROUND 22 corrected, same paths", r1(B.mean()), "| paired gain in plain plan", (P.yr - B.yr).round(1).tolist())
    E = add_day(R2, CNEW, a, True, wd=R)[0]; T2 = T.copy()
    for n in T.index.drop("bills"): T2.loc[n, "plan"] -= (np.log1p(D[n][:END].dropna()).mean() - np.log1p(E[n][:END].dropna()).mean()) * 365
    print("  2x costs", r1(paths(D, CNEW, a, T2, 1., kp, read="net", colour=True).mean()), "\n  plans at 2x", (100 * T2.plan).round(1).to_dict())
    print("  auction and TWM left out of the desk", one(g(CNEW[:5] + ["desk"])), "| small companies only", one(g(CNEW[:5] + ["fd_new"])), flush=True)
