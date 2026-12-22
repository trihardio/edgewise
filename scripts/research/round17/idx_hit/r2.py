"""Route 2: v10's entry (buy stop), exits shaped for hit rate; the whole trade-off curve. r2.py <universe>"""
from part import *
m, f, P = setup(); U, k, g = facts(m, f, P); un = sys.argv[1]
s, a14, tr, m100 = v10_signals(m, P, U[un], m["bull"]); F = fills_stop(P, s, START, END, a14); xm = P["Cf"] < m100
rows = [line2(f"R2 {un} v10", P, F, sl=3, trail=tr, exitm=xm, T=60)[0]]
go = lambda n, **kw: rows.append(line2(f"R2 {un} {n}", P, F, **kw)[0])
for tp in (.5, .75, 1, 1.5, 2, 3, 4, 6): go(f"all@{tp}ATR sl3", sl=3, f1=1, tp1=tp, trail=tr, exitm=xm)
for tp in (1, 1.5, 2, 3, 4, 6): go(f"all@{tp}ATR sl5 notrail", sl=5, f1=1, tp1=tp)
for tp in (.05, .1, .15): go(f"all@{tp:.0%} sl5 notrail", sl=5, f1=1, tp1p=tp)
for f1 in (.33, .5, .67):
    for tp in (.75, 1, 1.5, 2, 3): go(f"{f1:.0%}@{tp}ATR be runner", sl=3, f1=f1, tp1=tp, trail=tr, exitm=xm)
for f1 in (.5, .67):
    for tp in (1, 1.5, 2): go(f"{f1:.0%}@{tp}ATR sl5 be runner", sl=5, f1=f1, tp1=tp, trail=tr - 2 * a14, exitm=xm)
q = pd.DataFrame(rows); q.to_csv(f"out/r2_{un}.csv", index=False)
show(rows, "name n win be net aw al p5 net2x win_o net_o win_e net_e days".split())
