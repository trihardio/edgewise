"""The account rules, one by one and together, at three sizes; how many exchanges; the plan when the crash day is read minute by minute; and the size that gives round 22's own bad-case fall."""
from port import *; H = Path(__file__).resolve().parent; rows = []; NETTED = .866
def go(tag, b=None, **k): r = account(**k); rows.append(dict(tag=tag, **{a: k.get(a) for a in ("fc", "fu", "net", "keep", "nex", "cash", "crash")}, **{a: round(float(r[a]), 1) for a in ("plan", "lost", "bad", "fall", "half", "h_plan", "h_half", "plan2", "yr", "x2")}, add=round(added(r, b), 1) if b else 0, add2=round(added(r, b, "plan2"), 1) if b else 0)); return r
for fc, fu in ((1., 1.), (2., 1.), (2.25, 1.25)):
    z = dict(fc=fc, fu=fu); b = go("round 22", **z); go("netted", b, net=NETTED, **z)
    for k in (.6, .5, .4): go(f"keep {k}", b, keep=k, **z)
    for n in (3, 4): go(f"{n} exchanges", b, nex=n, **z)
    go("netted, half off", b, net=NETTED, keep=.5, **z); go("netted, half off, bills", b, net=NETTED, keep=.5, cash=.036, **z); go("the same, 3 exchanges", b, net=NETTED, keep=.5, cash=.036, nex=3, **z)
    for t, x in (("all shorts lost", 20.3 / 26.2), ("half the shorts lost", 9.4 / 26.2), ("same minute", 3.3 / 26.2)): r0 = go("round 22, " + t, net=x, **z); go("half off, bills, " + t, r0, net=x, keep=.5, cash=.036, **z)
    r0 = go("round 22, crash every 5 y", crash=.2, **z); go("rules, crash every 5 y", r0, net=NETTED, keep=.5, cash=.036, crash=.2, **z)
for fc in (2.2, 2.4, 2.6, 2.8): go("rules, bigger", net=NETTED, keep=.5, cash=.036, fc=fc)
q = pd.DataFrame(rows); q.to_csv(H / "p2_rules.csv", index=False); print(q.drop(columns=["net", "nex", "cash", "crash", "keep", "fu"]).to_string())
