"""First rebuild, before the lab's code was opened: the two 2027 shapes on own facts, nets, panel and simulator."""
import sys
from sim import *
tag = sys.argv[1]
s, g = load(tag); s0, _ = load(tag, 1)
A = dict(n=10, keep=40); B = dict(n=3, keep=12, use_gate=False)
def show(l, sc, **kw):
    r = sim(sc, g, **kw); print(f"{l:26}", stat(r), {k: round(float(v), 2) for k, v in r.attrs.items()}); return r
for nm, K in (("ten", A), ("three", B)):
    r = show(nm, s, **K); r.rename("ret").rename_axis("date").to_csv(ME / f"data/own_{nm}_{tag}.csv")
    show(nm + " 2x cost", s, **K, cost=2); show(nm + " nets only", s0, **K)
    print(nm, "offsets", [stat(sim(s, g, **K, off=o), 0) for o in range(1, 5)])
    show(nm + " 1 day late", s, **K, late=1); show(nm + " fill at close", s, **K, fill="close"); show(nm + " fill avg price 2020+", s, **K, fill="vw")
