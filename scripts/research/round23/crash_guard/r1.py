"""All weight rules: return change of both books, crash loss ratios early (to September 2024) and late, planned growth added."""
from rules import *; import sims; import port
Q = cube(); print(len(Q), "cascades"); rf, rl = port._R.flowc.dropna(), port._R.lean_two.dropna(); rf2, rl2 = port._R2.flowc.dropna(), port._R2.lean_two.dropna(); b = losses(Wf0, Wl0, Q); s = lambda W: (sims.flow_ret(W[0]), sims.lean_ret(W[1]), sims.flow_ret(W[0], 2.), sims.lean_ret(W[1], 2.)); s0 = s((Wf0, Wl0))
RULES = {"base": (Wf0, Wl0)}; med = VOL; ager = np.clip(720 / np.clip(AGE, 30, 720), 1, 24) ** .5
for c in (.005, .0075, .01, .015, .02, .03):
    for sd in ("both", "long"): RULES[f"cap {c} {sd}"] = cap(c, sd)
    RULES[f"cap {c} cash"] = cap(c, "both", False)
for k in (.5, 1.): 
    for wh in ("both", "lean"): RULES[f"vol^{k} {wh}"] = tilt(VOL, k, "both", wh); RULES[f"vol^{k} {wh} longs"] = tilt(VOL, k, "long", wh); RULES[f"young^{k} {wh}"] = tilt(ager, k, "both", wh); RULES[f"young^{k} {wh} longs"] = tilt(ager, k, "long", wh)
for a in (60, 120, 240): RULES[f"no longs under {a} days"] = drop(np.nan_to_num(AGE, nan=0) < a)
for n in (80, 120, 160): RULES[f"no longs under rank {n}"] = drop(np.nan_to_num(RKA, nan=999) > n); RULES[f"neither side under rank {n}"] = drop(np.nan_to_num(RKA, nan=999) > n, "both")
for x in (.9, .8, .7): RULES[f"longs x{x}"] = scale(x)
for x in (.8, .6): RULES[f"all x{x}"] = scale(x, x)
B1 = port.account(net=.8, keep=1.); rows = []
for n, W in RULES.items():
    v = s(W); l = losses(*W, Q); e, z = l.index < EARLY, l.index >= EARLY; ra = {f"{k}{t}": l[k][i].sum() / b[k][i].sum() for k in "AD" for t, i in (("e", e), ("l", z))}; o10 = l.loc["2025-10-10"] * 100
    new = {}; new2 = {}; dd = {}
    for q, r0, r02, i in (("flowc", rf, rf2, 0), ("lean_two", rl, rl2, 1)): d, d2 = (v[i] - s0[i]).reindex(r0.index).fillna(0), (v[i + 2] - s0[i + 2]).reindex(r0.index).fillna(0); new[q], new2[q] = r0 + d, r02 + d2; dd[q] = (round(36500 * d["2022":"2024-09"].mean(), 1), round(36500 * d["2024-10":].mean(), 1))
    r = port.account(new, new2, net=.8 * (ra["Ae"] * e.sum() + ra["Al"] * z.sum()) / len(l), N=4000); rows.append(dict(rule=n, dF_e=dd["flowc"][0], dF_l=dd["flowc"][1], dL_e=dd["lean_two"][0], dL_l=dd["lean_two"][1], **{k: round(x, 2) for k, x in ra.items()}, A10=round(o10.A, 1), D10=round(o10.D, 1), plan=round(r["plan"], 1), plan2=round(r["plan2"], 1), bad=round(r["bad"], 1), add=round(port.added(r, B1), 1), add2=round(port.added(r, B1, "plan2"), 1))); print(*rows[-1].values(), flush=True)
pd.DataFrame(rows).to_csv(H / "r1_rules.csv", index=False)
