"""Route 2b: at most three of v10's entry conditions, always with the new 250-day high; three hit-rate exits. r2b.py <universe>"""
from part import *
import itertools
m, f, P = setup(); U, k, g = facts(m, f, P); un = sys.argv[1]; C, Cf = m["C"], m["Cf"]
_, a14, tr, m100 = v10_signals(m, P, U[un], m["bull"]); xm = P["Cf"] < m100; hh = Cf.rolling(250, min_periods=250).max()
ap = pd.DataFrame(a14, C.index, C.columns) / Cf
K = {"G12": Cf / Cf.shift(252) - 1 > .269, "BASE": hh.shift(1) <= hh.shift(21), "MA": ma(m, 50) > ma(m, 200), "CALM": ap.rolling(250, min_periods=200).rank(pct=True) < .67}
new = (C > hh.shift(1)) & U[un]; rows = []
E = {"half@2 sl5": dict(sl=5, f1=.5, tp1=2, trail=tr - 2 * a14, exitm=xm), "all@3 sl5": dict(sl=5, f1=1, tp1=3), "all@4 sl5": dict(sl=5, f1=1, tp1=4)}
for r in (0, 1, 2):
    for c in itertools.combinations(K, r):
        S = new.copy()
        for x in c: S &= K[x]
        F = fills_stop(P, S.to_numpy() & g["bull"][:, None], START, END, a14)
        for en, e in E.items(): rows.append(line2(f"R2b {un} NH250{''.join('+' + x for x in c)} {en}", P, F, **e)[0])
pd.DataFrame(rows).to_csv(f"out/r2b_{un}.csv", index=False)
show(rows, "name n win be net p5 net2x win_o net_o p5_o o2x win_e net_e p5m days".split())
