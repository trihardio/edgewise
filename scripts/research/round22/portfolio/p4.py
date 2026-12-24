"""Step 4: combinations, weight rules, volatility target, leverage from 1x up."""
from mix22 import *
R, R2, T, D = data(); G6 = N6; show = lambda q, c: print(q[c].to_string(index=False), flush=True); C = ["name", "fc", "fu", "L", "gross", "yr", "sr", "dd", "wm", "x2", "plan", "lo", "hi", "bad", "wmbad", "half", "h_yr", "h_half", "lost"]
b = {f: row(R, R2, D, T, "changed six", G6, fc=f) for f in (1., 2.)}; rows = []; print("combinations")
for n, m in (("changed six", G6), ("+ leaders for vote", ["leaders_r" if x == "vote_new1" else x for x in G6]), ("+ nine with list for vote", ["ninelist_r" if x == "vote_new1" else x for x in G6]), ("+ Crash Net", G6 + ["crash_new"]), ("+ Auction Clock", G6 + ["auction"]), ("without engine A", [x for x in G6 if x != "engineA"]), ("Lean on OKX coins", ["leanokx2" if x == "lean_two" else x for x in G6]),
             ("later: + Nasdaq Day", G6 + ["nqday"]), ("later: + Nasdaq Day, Opening Pairs", G6 + ["nqday", "oap"]), ("later: + Nasdaq Day, Echo", G6 + ["nqday", "echo"]), ("later: + Nasdaq Day, Opening Pairs, Echo", G6 + ["nqday", "oap", "echo"]), ("later: Nasdaq Day for engine A", [x for x in G6 if x != "engineA"] + ["nqday"]), ("later: + Nasdaq Day, Pick Book", G6 + ["nqday", "pickbook"]), ("later: + Nasdaq Day, Gate", G6 + ["nqday", "gate"]), ("later: + Nasdaq Day, Year-High", G6 + ["nqday", "yhl"])):
    for f in (1., 2.): r = row(R, R2, D, T, n, m, fc=f); rows.append(r | dict(added=added(r, b[f]), **gain(r["x"], b[f]["x"])))
show(table(rows, "menus.csv"), ["name", "fc", "yr", "sr", "dd", "x2", "plan", "bad", "half", "h_yr", "added", "gain", "t"])
print("how the January weights are set (tested, rolled forward)"); v = []
for how, n in (("E", "equal risk"), ("S", "equal risk, tilted by past Sharpe cut for luck"), ("N", "equal money")):
    for fc in (1., 2.): s = summ(chain(R, G6, C40, fc, how=how)); w, m = alloc(R, 2027, G6, C40, fc, how=how); f = forward(D, T, w, m, N=6000); v.append(dict(weights=n, fc=fc, **{k: s[k] for k in ("yr", "sr", "dd", "wm")}, plan=f["yr"], bad=f["dd_bad"], half=f["half"], units=" ".join(f"{a}:{100*b:.0f}" for a, b in w.items()))); print(v[-1])
pd.DataFrame(v).to_csv(P / "weights.csv", index=False)
print("volatility target: each place scaled by its last 60 days against the year before, resizes pay 0.1%"); v = []
for fc in (1., 2.):
    for vt in (None, 1., 1.25, 1.5, 2.): s, s2 = (summ(chain(R, G6, C40, fc, vt=vt, vtcost=c)) for c in (.001, 0.)); v.append(dict(crypto=fc, most_scaled_up=vt, **{k: s[k] for k in ("yr", "sr", "dd", "wm")}, yr_free=s2["yr"])); print(v[-1])
pd.DataFrame(v).to_csv(P / "voltarget.csv", index=False)
print("leverage"); rows = [row(R, R2, D, T, "six", G6, C35 if fc == 0 else C40, fc or 1., N=8000) for fc in (0, 1., 1.25, 1.5, 1.75, 2., 2.25, 2.5, 3., 4., 5.)] + [row(R, R2, D, T, "six, US borrowed", G6, fc=fc, fu=u, N=8000) for fc, u in ((1., 1.5), (1.75, 1.5), (2., 1.5), (2.25, 1.5), (2.5, 1.5), (3., 2.))]
rows[0]["name"] = "six, steady caps"; show(table(rows, "leverage.csv"), C)
