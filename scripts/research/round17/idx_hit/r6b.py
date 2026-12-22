"""Route 6b: neighbours of 'IHSG falls 2% from its 5-day high inside its bull label, buy calm leaders'. Three conditions: the leader rank,
the calm ATR, the index drop. One change at a time. r6b.py 1|2"""
from part import *
m, f, P = setup(); U, k, g = facts(m, f, P); C, Cf = m["C"], m["Cf"]; X = m["X"]; u1 = U["1bn"]; rows = []
pr = pd.DataFrame(P["a14"], C.index, C.columns).rolling(250, min_periods=200).rank(pct=True); f5 = lambda n: X / X.rolling(n).max() - 1
B = dict(sl=5, f1=.5, tp1=2, T=120, buystop=False)
def S(score="smooth", top=.2, calm=.67, D=None, gate="bull", u=u1, first=True):
    D = (f5(5) < -.02) if D is None else D; q = (D & ~D.shift(1, fill_value=False)) if first else D
    L = rk(f[score], u) > 1 - top; return (L & (pr < calm)).to_numpy() & (q.to_numpy() & (g[gate] if isinstance(gate, str) else gate))[:, None]
go = lambda n, s=None, **kw: rows.append(line2(f"R6b {n}", P, fills_open(P, S() if s is None else s, START, END), **{**B, **kw})[0])
go("base")
if sys.argv[1] == "1":
    for x in (1, 1.5, 3, 4): go(f"tp1={x}", tp1=x)
    for x in (3, 4, 6, 8): go(f"sl={x}", sl=x)
    for x in (20, 40, 60, 90): go(f"T={x}", T=x)
    for x in (.33, .67, 1): go(f"f1={x}", f1=x)
    for x in (3, 4, 6): go(f"all at {x} ATR", f1=1, tp1=x)
else:
    for x in ("mom252", "mom63", "hi52", "resmom", "mom126"): go("rank " + x, S(x))
    for x in (.1, .3, .4): go(f"top {x:.0%}", S(top=x))
    for x in (.5, .8, 1.01): go(f"calm<{x}", S(calm=x))
    for x in (.01, .015, .025, .03): go(f"drop {x:.1%}", S(D=f5(5) < -x))
    for x in (3, 10, 20): go(f"2% off {x}-day high", S(D=f5(x) < -.02))
    go("every day of the dip", S(first=False)); go("5bn+ tier", S(u=U["5bn"])); go("gate br50>.5", S(gate="br50")); go("gate IHSG>200d", S(gate=m["x200"].to_numpy())); go("no gate", S(gate="all")); go("only when gate shut", S(gate=~g["bull"]))
show(rows, "name n win be net p5 net2x win_o net_o o2x win_e net_e p5m days".split())
