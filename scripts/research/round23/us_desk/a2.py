"""Report Day at the opening auction on the repaired table: alone, and inside the Filing Drift account. Names without an opening price: left out, or (harsh) bought and flat before costs."""
from rdlib import *
E = cand(); ok = (E.ok & (E.yr >= 2014)).values; op = np.isfinite(E.r1.values); d = E.e0.values; S = {k: np.nan_to_num(E[k].values) for k in "zsg"}; bad = d < 0; ok = ok & ~bad; d = np.maximum(d, 0); net = opening(E); harsh = np.where(op, net, -(2 * E.hsc + .002)); A = dict(np.load(H / "data/a1.npz")); ALL = list(range(54)); hf = {Y: (1., 0) for Y in range(2014, 2027)}
def alone(w, x, n): r = TB + np.bincount(d[w > 0], (w * np.nan_to_num(x))[w > 0], T); s = show(n, r); return r
for n, sc in (("all three scores", "zsg"), ("z only", "z"), ("s only", "s"), ("g only", "g")):
    w = weights(d, ok & op, S, sc); r = alone(w, net, f"Report Day alone, opening, {n}"); m = E.yr.values >= 2016
    if n[0] == "a": alone(w, opening(E, 2.), "   2x costs"); alone(w, opening(E, 1., .003), "   30 bps worse than the table's opening"); wh = weights(d, ok, S, sc); alone(wh, harsh, "   names without an opening bought, flat"); W0, WH = w, wh
print("money used on a trading day", np.bincount(d[W0 > 0], W0[W0 > 0], T)[(np.bincount(d[W0 > 0], minlength=T) > 0) & (yr >= 2016)].mean().round(3), "highest", np.bincount(d, W0, T).max().round(2), "days", ((np.bincount(d[W0 > 0], minlength=T) > 0) & (yr >= 2016)).sum(), "largest single weight", W0.max().round(3))
Yh = {2014: (0., 0), 2015: (0., 0), 2016: (1., 2), 2017: (1., 2), 2018: (1., 2), 2019: (1., 2), 2020: (1., 3), 2021: (1., 3), 2022: (1., 3), 2023: (1., 3), 2024: (1., 3), 2025: (1., 3), 2026: (1., 0)}
b, u = run(ALL, 3, hedge=Yh); show("Filing Drift all versions, hedged", b)
for n, w, x, k in (("+ Report Day x1", W0, net, 1), ("+ Report Day x2", W0, net, 2), ("+ Report Day x3", W0, net, 3), ("+ Report Day x2, harsh", WH, harsh, 2)): r, v = run(ALL, 3, hedge=Yh, rd=rdarr(E, w * k, x)); show(n, r); diff(r, b); print("      money in Report Day on its days", v["rd"][v["rd"] > 0].mean().round(2), "corr", np.corrcoef(r - b, b)[0, 1].round(2))
b2, _ = run(ALL, 3, hedge=Yh, cost=2.); r, _ = run(ALL, 3, hedge=Yh, cost=2., rd=rdarr(E, W0 * 2, opening(E, 2.))); show("Filing Drift 2x costs", b2); show("+ Report Day x2, 2x costs", r)
