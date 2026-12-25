"""Calm in Bulls inside the bull gate only (both sides know that gate): best 5 of 24 each January against all 24 and 12 with the stop."""
from calm import *
B = [g for g in GRID if g[4] == "bull"]; VB = V0[[name(g) for g in B]]; C = lambda r: r[r.index.year >= 2022]; out = {}
def pk(k):
    P = {}
    for y in range(2020, 2027): p = VB[VB.index.year < max(y, 2022)]; P[y] = [B[VB.columns.get_loc(c)] for c in (p.mean() / p.std()).fillna(-9).nlargest(k).index]
    return P
def do(nm, ch, k):
    a, tr, od = book(ch, detail=True); b = book(ch, cm=2.); out[nm] = C(a); go("calm_in_bulls", nm + f" [{od:.0f} orders]", k, C(a), C(b), "bull gate given"); return C(a)
P5, P1 = pk(5), pk(1); a5 = do("bull only: best 5 each January", lambda y: P5[y], 5); a1 = do("bull only: best 1 each January", lambda y: P1[y], 1); a24 = do("bull only: all 24", lambda y: B, 24)
for x, n in ((a5, "5"), (a1, "1")): print("all 24 minus best", n, *map(float, diff_t(a24, x)), "at equal swings", *map(float, diff_t(a24 * float(x.std() / a24.std()), x)))
