"""Step 7: leverage from 1x up. fc = crypto positions per dollar of crypto money, relative to each book's own 1x. fu = the same for the US broker (5.5% on borrowed money). IDX never borrows."""
from mix import *
R, D = pd.read_parquet(H / "data/R.parquet"), pd.read_parquet(H / "data/D.parquet"); T = plan_table(R); R2 = load(2)
C35, C40, C50 = dict(cr=.35, id=.35, us=.4), dict(cr=.5, id=.4, us=.4), dict(cr=.5, id=.5, us=.4)
TWO = ["flow2", "lean", "vote", "nthree", "engineA", "filing"]; HOT = ["flow2", "lean", "nthree", "engineA"]; HOTV = ["flow2", "lean", "vote", "nthree", "engineA"]; HOTT = ["flow2", "lean", "nthree", "engineA", "twmain"]; CORE = ["flow2", "listing2", "leaders", "nrank", "state", "engineA", "cef"]; R19HOT = ["flow2", "listing2", "leaders", "nthree", "pyramid", "engineA"]
rows = []
def row(name, menu, cap, fc, fu):
    x = chain(R, menu, cap, fc, fu); s = summ(x); w, m = alloc(R, 2027, menu, cap, fc, fu); f, h = (forward(D, T, w, m, fu, c, N=6000) for c in ("plan", "half")); lost = min(1., sum(w[n] * CRASH.get(n, .3) for n in w.index if PL[n] == "cr") / m["cr"])
    rows.append(dict(menu=name, fc=fc, fu=fu, L=round(w.sum(), 2), money="/".join(f"{100*v:.0f}" for v in m), gross=round(notional(w, m), 1), yr=s["yr"], sr=s["sr"], dd=s["dd"], wm=s["wm"], x2=summ(chain(R2, menu, cap, fc, fu))["yr"], plan=f["yr"], lo=f["lo"], hi=f["hi"], d50=f["dd"], d95=f["dd_bad"], w50=f["wm"], w95=f["wm_bad"], half=f["half"], down=f["down"], h_yr=h["yr"], h_half=h["half"], crlost=round(100 * lost)))
for fc in (1, 1.5, 2, 2.5, 3, 4, 5): row("two", TWO, C40, fc, 1)
for fc, fu in ((2, 1.25), (2, 1.5), (3, 1.5), (5, 1.5)): row("two", TWO, C40, fc, fu)
row("two35", TWO, C35, 1, 1); row("two35", TWO, C35, 1.5, 1)
for nm, me in (("hot", HOT), ("hotv", HOTV), ("hotT", HOTT)):
    for fc in (1, 2, 2.3, 3): row(nm, me, C40, fc, 1)
row("hotv50", HOTV, C50, 2, 1); row("hotv50", HOTV, C50, 2, 1.5); row("two+tw", TWO + ["twmain"], C40, 2, 1); row("r19 core", CORE, C40, 2, 1); row("r19 hot", R19HOT, C40, 2.5, 1); row("r19 hot", R19HOT, C40, 1.5, 1)
t = pd.DataFrame(rows); t.to_csv(H / "leverage.csv", index=False); print(t.to_string(index=False))
