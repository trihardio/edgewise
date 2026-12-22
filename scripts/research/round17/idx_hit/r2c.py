"""Route 2c: neighbours of the 2-condition rule (new 250-day high + calm ATR), one change at a time, 1bn+ tier. r2c.py <part 1|2>"""
from part import *
m, f, P = setup(); U, k, g = facts(m, f, P); C, Cf = m["C"], m["Cf"]; u1 = U["1bn"]
_, a14, tr, m100 = v10_signals(m, P, u1, m["bull"]); xm = P["Cf"] < m100
ap = pd.DataFrame(a14, C.index, C.columns) / Cf; pr = ap.rolling(250, min_periods=200).rank(pct=True); hi = lambda n: C > Cf.rolling(n, min_periods=n).max().shift(1)
tck = pd.DataFrame(P["tick"], C.index, C.columns); T0 = lambda a: tr - (a - 3) * a14
B = dict(sl=5, f1=.5, tp1=2, trail=T0(5), exitm=xm); rows = []
S0 = hi(250) & (pr < .67) & u1; sig = lambda S, gate="bull": S.to_numpy() & (g[gate] if isinstance(gate, str) else gate)[:, None]
go = lambda n, S=S0, gate="bull", fl=None, **kw: rows.append(line2(f"R2c {n}", P, (fl or (lambda s: fills_stop(P, s, START, END, a14)))(sig(S, gate)), **{**B, **kw})[0])
if sys.argv[1] == "1":
    go("base")
    for x in (.33, .67, .8): go(f"f1={x}", f1=x)
    for x in (1.5, 2.5, 3): go(f"tp1={x}", tp1=x)
    for x in (3, 4, 6, 8): go(f"sl={x}", sl=x)
    for x in (3, 4, 6, 8): go(f"trail={x}", trail=T0(x))
    for x in (30, 40, 90, 120): go(f"T={x}", T=x)
    go("no MA100 exit", exitm=None); go("no trail", trail=None); go("runner stop stays", be1=False); go("no trail, no MA100, T120", trail=None, exitm=None, T=120)
else:
    for x in (.5, .6, .75, .9): go(f"calm<{x}", hi(250) & (pr < x) & u1)
    for x in (60, 120, 180): go(f"new {x}-day high", hi(x) & (pr < .67) & u1)
    for x in (.0035, .005, .0075): go(f"tick<={x:.2%}", S0 & (tck <= x))
    for x in (2e9, 1e10, 2e10): go(f"value>={x/1e9:.0f}bn", S0 & (f["val20"] >= x))
    x200 = m["x200"].to_numpy(); b5 = m["br50"].to_numpy()
    for n, q in (("br50>.5", b5 > .5), ("br50>.4", b5 > .4), ("IHSG>200d", x200), ("no gate", g["all"])): go("gate " + n, gate=q)
    go("next open instead of buy stop", fl=lambda s: fills_open(P, s, START, END), buystop=False)
    go("buy stop live 1 session", fl=lambda s: fills_stop(P, s, START, END, a14, 1)); go("buy stop live 5 sessions", fl=lambda s: fills_stop(P, s, START, END, a14, 5))
pd.DataFrame(rows).to_csv(f"out/r2c_{sys.argv[1]}.csv", index=False)
show(rows, "name n win be net p5 net2x win_o net_o o2x win_e net_e p5m days".split())
