"""The idle half at work, and the crash day read as it would really go: every short lost at the worst minute, longs kept to the end of the day (mark 20.3% inside the day, 4.6% for good, at 1x)."""
from port import *; H = Path(__file__).resolve().parent; rows = []
def go(tag, b=None, **k): r = account(**k); rows.append(dict(tag=tag, fc=k["fc"], **{a: round(float(r[a]), 1) for a in ("plan", "lost", "bad", "fall", "half", "h_plan", "h_half", "plan2", "yr", "sr", "dd", "x2")}, money=r["money"], add=round(added(r, b), 1) if b else 0, add2=round(added(r, b, "plan2"), 1) if b else 0)); return r
for fc, fu in ((1., 1.), (2., 1.), (2.25, 1.25)):
    z = dict(fc=fc, fu=fu); k = dict(net=.866, keep=.5, cash=.036); b = go("round 22", **z); go("A netted, half in bills", b, **k, **z)
    for wk in (.4, .8): go(f"B idle half works x{wk}", b, work=wk, **k, **z)
    y = dict(net=20.3 / 26.2, shut=4.6 / 26.2); b = go("round 22, shorts lost, longs kept", **y, **z); go("A, shorts lost, longs kept", b, **y, keep=.5, cash=.036, **z); go("B x0.8, shorts lost, longs kept", b, **y, keep=.5, cash=.036, work=.8, **z)
pd.DataFrame(rows).to_csv(H / "p3_work.csv", index=False); print(pd.DataFrame(rows).to_string())
