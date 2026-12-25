"""Bigger crypto size once the loss is capped by what stands on the exchange. One crash day in ten and in five years."""
from port import *; H = Path(__file__).resolve().parent; rows = []
for cr in (.1, .2):
    b = account(fc=2., crash=cr)
    for fc in (2., 2.25, 2.5, 2.8, 3.):
        for k in (1., .6, .5): r = account(fc=fc, net=1. if k == 1. else .866, keep=k, cash=0. if k == 1. else .036, crash=cr); rows.append(dict(crash=cr, fc=fc, keep=k, **{a: round(float(r[a]), 1) for a in ("plan", "lost", "bad", "fall", "half", "h_plan", "h_half", "plan2")}, add=round(added(r, b), 1), add2=round(added(r, b, "plan2"), 1)))
q = pd.DataFrame(rows); q.to_csv(H / "p4_size.csv", index=False); print(q.to_string())
