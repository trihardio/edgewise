"""Step 3: which crypto books and how much of them, which whole menu, leverage from 1x up, volatility targeting."""
from mix21 import *
R, R2, D = (pd.read_parquet(P / f"data/{k}.parquet") for k in ("R", "R2", "D")); T = plan(R); BASE = ["vote", "nthree", "engineA", "filing"]; F2 = ["flowv", "leanv"]
def row(name, menu, cap=C40, fc=1., fu=1., N=6000, vt=None):
    x = chain(R, menu, cap, fc, fu, vt); s = summ(x); w, m = alloc(R, 2027, menu, cap, fc, fu); f, h = (forward(D, T, w, m, fu, c, N=N) for c in ("plan", "half")); lost = sum(w[n] * CRASH.get(n, .3) for n in w.index if PL[n] == "cr") / m["cr"]
    return dict(menu=name, fc=fc, fu=fu, L=round(w.sum(), 2), money="/".join(f"{100*v:.0f}" for v in m), gross=round(notional(w, m), 1), yr=s["yr"], sr=s["sr"], dd=s["dd"], wm=s["wm"], x2=summ(chain(R2, menu, cap, fc, fu))["yr"], plan=f["yr"], lo=f["lo"], hi=f["hi"], bad=f["dd_bad"], wmbad=f["wm_bad"], half=f["half"], down=f["down"], h_yr=h["yr"], h_half=h["half"], lost=round(100 * lost))
show = lambda q, f: (q.to_csv(P / f, index=False), print(q.astype({c: float for c in q if q[c].dtype == object and c not in ("menu", "money")}).to_string(index=False), flush=True))
print("crypto side, each at crash loss of 28, 41 and 55% of the crypto money (peak gross at most 3)")
rows = []
for nm, cr in (("flow,lean (round 20)", ["flow2", "lean"]), ("flow,lean + lists", F2), ("shared", ["shared"]), ("shared,lean", ["shared", "leanv"]), ("shared,flow,lean", ["shared"] + F2), ("flow,lean,carry", F2 + ["carry3"]), ("flow,lean,reopen", F2 + ["reopen"]), ("flow,lean,picker", F2 + ["pickerv"]), ("flow,leanokx", ["flowv", "leanokx"])):
    w, m = alloc(R, 2027, cr + BASE, C40); l1 = sum(w[n] * CRASH[n] for n in cr) / m["cr"]; g1 = notional(w, m)
    for tgt in (.41, .55): rows.append(row(nm, cr + BASE, fc=round(min(tgt / l1, 3 / g1), 2)))
show(pd.DataFrame(rows), "crypto_side.csv")
print("whole menus"); A21 = F2 + BASE; rows = []
for nm, mn in (("round 20", R20A), ("lists", A21), ("lists+auction", A21 + ["auction"]), ("lists+auction+crowd", A21 + ["auction", "crowd"]), ("lists+taiwan", A21 + ["twpub"]), ("lists+taiwan+auction", A21 + ["twpub", "auction"]), ("lists, crowd for A, auction", [n for n in A21 if n != "engineA"] + ["crowd", "auction"]), ("lists+auction-filing", [n for n in A21 if n != "filing"] + ["auction"])):
    for fc in (1., 2.): rows.append(row(nm, mn, fc=fc))
show(pd.DataFrame(rows), "menus.csv")
rows = []; print("leverage")
for nm, mn in (("lists", A21), ("lists+auction", A21 + ["auction"])):
    for fc in (1., 1.5, 1.75, 2., 2.5, 3., 4., 5.): rows.append(row(nm, mn, fc=fc))
    rows.append(row(nm, mn, fc=2., fu=1.5))
show(pd.DataFrame(rows), "leverage_before_hedge.csv")
print("volatility target (no charge for the extra resizing)")
for mn in (A21, A21 + ["auction"]):
    for vt in (None, 1., 1.25, 1.5, 2.): s = summ(chain(R, mn, C40, 2., vt=vt)); print(vt, float(s["yr"]), float(s["sr"]), float(s["dd"]), float(s["wm"]))
