"""One account that holds both books and trades once a day at 04:00 UTC (Flow four hours later than now) against two books that trade by themselves. One simulator (round 22's reviewer's), same costs."""
from rules import *; import sims; L = sims.L; b = lambda W: sims._back(W, sims._lr, sims._lc); Wf, Wl = b(Wf0), b(Wl0); s0 = L.days.get_loc(pd.Timestamp("2023-11-01")); J = AF * Wf + AL * Wl; r0, c0 = L.prices(hour=0); rows = []
for bd in (0., .0005, .001, .002, .004):
    for cx in (1., 2.):
        kw = dict(cost=cx, s0=s0, detail=True); f0, tf0, gf0, _ = L.account(Wf, bd, r=r0, can=c0, **kw); f4, tf4, _, _ = L.account(Wf, bd, **kw); l, tl, gl, _ = L.account(Wl, bd, **kw); jj, tj, gj, _ = L.account(J, bd * .5, **kw); z = pd.DataFrame(dict(now=AF * f0 + AL * l, both4=AF * f4 + AL * l, joint=jj))["2024-01":"2026-11-30"]
        rows.append(dict(band=bd, cost=cx, **{f"{k}_{a}": v for k in z for a, v in sims.st(z[k]).items()}, turn_two=round(float((AF * tf4 + AL * tl).mean()), 3), turn_joint=round(float(tj.mean()), 3), gross_two=round(float((AF * gf0 + AL * gl).mean()), 2), gross_joint=round(float(gj.mean()), 2)))
q = pd.DataFrame(rows); q.to_csv(H / "r3_joint.csv", index=False); print(q.astype(float).round(2).to_string())
