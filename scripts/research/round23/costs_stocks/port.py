"""What the cheaper forms add to the six-book portfolio. Round 22's planner (mix22.py) unchanged; new books get the h of the old form and, where the reviewer
gave a number to expect, that number plus half of the change in tested return."""
import sys, pathlib
import numpy as np, pandas as pd
MY = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(MY.parents[1] / "round22/portfolio")); sys.dont_write_bytecode = True
import mix22 as X
from mix22 import *
R, R2 = (pd.read_parquet(X.P / f"data/{k}.parquet") for k in ("R", "R2")); fxr = fx().pct_change(); di = pd.DatetimeIndex(np.load(MY / "data/ix/days.npy")); us = np.load(MY.parents[1] / "round19/us_factory/data/meta.npz")["days"]; NM = []
cg = lambda s: (1 + s.dropna()).prod() ** (365 / len(s.dropna())) - 1


def add(n, like, r1, r2, d, idr):
    s = []
    for r in (r1, r2):
        o = np.asarray(r); k = np.asarray(d >= pd.Timestamp("2011-01-01" if idr else "2016-01-01")); z = X.day(pd.DataFrame(dict(d=d[k].astype(str), r=o[k]))); s.append((1 + z) * (1 + fxr.reindex(z.index).fillna(0)) - 1 if idr else z)
    v = list(X.ALL[like]); v[6] = None if v[6] is None else (v[6] / 100 if v[6] > 1 else v[6]) + .5 * (cg(s[0]) - cg(R[like])); X.ALL[n] = tuple(v); X.NAMES.append(n); X.PL[n] = X.PL[like]; X.G[n] = X.G[like]; X.WHEN[n] = "now"; R[n] = s[0]; R2[n] = s[1]; NM.append(n)
    print(n, "in dollars", round(100 * cg(s[0]), 1), "2x", round(100 * cg(s[1]), 1), "| old form", round(100 * cg(R[like]), 1), "2x", round(100 * cg(R2[like]), 1), "correlation", round(R[n].corr(R[like]), 3))


FI = np.load(MY / "data/final_idx.npz"); ve, te = ([FI[f"{k}|{c}"] for c in (1, 2)] for k in ("vote_book_trade_to_edge", "neural_three_averaged")); vr = np.load(MY / "data/roll_vote.npy"); add("vote_edge", "vote_new1", ve[0], ve[1], di, True); add("vote_strict", "vote_new1", vr[0], vr[1], di, True); add("three_avg", "three_new", te[0], te[1], di, True)
ud = pd.DatetimeIndex(us); z = np.load(MY / "data/us2.npz"); add("fresh_b", "fresh_d", z["IWM short (live)|1"], z["IWM short (live)|2"], ud, False); add("fresh_twm", "fresh_d", z["TWM, band 2%|1"], z["TWM, band 2%|2"], ud, False)
q = np.load(MY / "data/us3.npz"); add("fresh_auc", "fresh_d", q["blend|auction sale + TWM|1"], q["blend|auction sale + TWM|2"], ud, False); add("fresh_quarter", "fresh_d", q["blend|quarter lost + TWM|1"], q["blend|quarter lost + TWM|2"], ud, False)
T = plan(R); T["x2"] = (np.log1p(R.loc[:END, T.index]).mean() - np.log1p(R2.loc[:END, T.index]).mean()) * 365; D = dense(R, [n for n in X.NAMES if n in R]); print((100 * T.loc[["vote_new1", "three_new", "fresh_d"] + NM, ["mean", "vol", "a", "b", "c", "plan", "x2"]]).round(1).to_string()); rows = []
S = ["flowc", "lean_two", "vote_new1", "three_new", "engineA", "fresh_b"]; sw = lambda **k: [k.get(n, n) for n in S]


def drag(menu, cap, fc): w, m = alloc(R, 2027, menu, cap, fc, 1.); f = pd.DataFrame([forward(D, T, w, m, 1., N=6000, seed=k, drag=T.x2) for k in (7, 8)]).mean(); return round(f.yr, 1), round(f.dd_bad, 1)


MENUS = (("six books as they run", S), ("Vote: trade to the edge", sw(vote_new1="vote_edge")), ("Vote: strict January choice", sw(vote_new1="vote_strict")), ("Three: average of versions", sw(three_new="three_avg")), ("Filing Drift: TWM for the IWM short", sw(fresh_b="fresh_twm")), ("the three together", sw(vote_new1="vote_edge", three_new="three_avg", fresh_b="fresh_twm")),
         ("Filing Drift: closing auction sales + TWM", sw(fresh_b="fresh_auc")), ("Filing Drift: quarter spread lost + TWM", sw(fresh_b="fresh_quarter")), ("everything", sw(vote_new1="vote_edge", three_new="three_avg", fresh_b="fresh_auc")))
for ac, cap, fc in (("steady", C35, 1.), ("aggressive", C40, 2.)):
    b = None
    for nm, mn in MENUS:
        r = row(R, R2, D, T, nm, mn, cap, fc); p2, b2 = drag(mn, cap, fc); x2 = chain(R2, mn, cap, fc); r |= dict(plan2=p2, bad2=b2, x2x=x2); b = b or r; g, g2 = gain(r["x"], b["x"]), gain(x2, b["x2x"]); ad2 = round(((p2 - 4) / b2 / ((b["plan2"] - 4) / b["bad2"]) - 1) * (b["plan2"] - 4), 1)
        print(f"{ac:10s} {nm:42s} tested {r['yr']:5.1f}% Sh {r['sr']:.2f} fall {r['dd']:4.1f} | 2x {r['x2']:5.1f}% | gain at equal swings {g['gain']:+.1f} ({g['glo']:+.1f} to {g['ghi']:+.1f}) t {g['t']} ; 2x {g2['gain']:+.1f} t {g2['t']} | plan {r['plan']} bad {r['bad']} half {r['half']} added {added(r, b):+.1f} | 2x plan {p2} bad {b2} added {ad2:+.1f} | {r['years']}", flush=True)
        rows.append({k: v for k, v in r.items() if k not in ("x", "x2x")} | dict(account=ac, added=added(r, b), added2=ad2)); r["x"].rename("ret").rename_axis("date").to_csv(MY / f"data/port_{ac}_{len(rows)}.csv")
pd.DataFrame(rows).to_csv(MY / "portfolio.csv", index=False)
