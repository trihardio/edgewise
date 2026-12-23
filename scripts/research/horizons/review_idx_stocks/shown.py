"""As shown on the page: tick rounding, app-length history, rows with no trade that day, long spans with delisted names, design choice."""
import sys
import numpy as np, pandas as pd
import ranges as R, stress as X
from data import ROOT
tick = lambda p: np.select([p < 200, p < 500, p < 2000, p < 5000], [1, 2, 5, 10], 25)
rnd = lambda b: np.maximum(1, np.round(b/tick(b))*tick(b))
P = X.P
if "round" in sys.argv:
    for sp in R.SP:
        d, q, ok = X.run(P, sp, 0); raw = d["raw"]; lo, hi = rnd(raw*np.exp(q["m"][:, 0])), rnd(raw*np.exp(q["m"][:, 4])); fin = raw*np.exp(d["y"]); inn = (fin >= lo-1e-6) & (fin <= hi+1e-6); one = lo == hi
        print(sp, "as shown", round(100*inn[ok].mean(), 1), "|", " ".join(f"{a}-{b}: {100*inn[m].mean():.0f}% one-price {100*one[m].mean():.0f}%" for a, b in ((1, 9), (10, 49), (50, 50), (51, 99), (100, 199), (200, 10**9)) for m in [ok & (raw >= a) & (raw <= b)]), "| at 50: ends under 50", round(100*(fin[ok & (raw == 50)] < 49.5).mean(), 1), "% shown low under 50", round(100*(lo[ok & (raw == 50)] < 50).mean(), 1), flush=True)
if "short" in sys.argv:  # the app's files start on 2021-11-23
    x, hold, v, ok, fam, c, tr, D = P; s = D >= "2021-11-23"; xs = x[s]; r2 = xs.diff()**2; e = lambda h: r2.ewm(halflife=h, min_periods=120).mean()
    v2 = {"fast": r2.ewm(alpha=.06, min_periods=20).mean(), "medium": r2.ewm(halflife=63, min_periods=60).mean(), "slow": e(756), "all": r2.expanding(120).mean()}
    ok2 = ok[s] & v2["slow"].notna() & (v2["slow"] > 0) & (v2["fast"] > 0); v2 = {k: a.clip(lower=.005**2) for k, a in v2.items()}; fam2 = np.digitize(np.sqrt(v2["slow"].to_numpy()), (.025, .04))
    P2 = (xs, hold[s], v2, ok2, fam2, c[s], tr[s], D[s])
    for sp in R.SP:
        d, q, k = X.run(P2, sp, 0); print("history from 2021-11:", sp, "n", int(k.sum()), "held", X.held(d, q["m"], k), flush=True)
    for y in ("2024-07-01", "2026-12-23"):
        a, b = D.get_loc(y), D[s].get_loc(y); m = ok2.to_numpy()[b]; w = np.sqrt((v2["slow"].to_numpy()[b]/v["slow"].to_numpy()[a])[m]); w2 = np.sqrt((v2["all"].to_numpy()[b]/v["all"].to_numpy()[a])[m])
        print(y, "stocks", m.sum(), "other group", int((fam[a] != fam2[b])[m].sum()), "slow vol ratio 5/50/95%", np.quantile(w, [.05, .5, .95]).round(3), "all", np.quantile(w2, [.05, .5, .95]).round(3))
if "idle" in sys.argv:
    x, hold, v, ok, fam, c, tr, D = P; idle = ~tr & (tr.rolling(20, min_periods=20).sum() >= 5) & v["slow"].notna(); P3 = (x, hold, v, idle | ok, fam, c, tr, D); T = tr.to_numpy()
    for sp in R.SP:
        d, q, k = X.run(P3, sp, 0); no = ~T[d["pos"], d["key"]]; print("no trade that day:", sp, "share of page forecasts", round(100*(no & k).sum()/k.sum(), 1), "% held", X.held(d, q["m"], k & no), "| traded", X.held(d, q["m"], k & ~no), flush=True)
if "long" in sys.argv:
    for h, name in ((252, "1y"), (756, "3y")):
        for dl, sold in ((.1, R.GONE_OK), (.1, R.GONE_OK | {"RMBA"}), (1., R.GONE_OK), (.01, R.GONE_OK)):
            p = R.panel(dl, sold); d = R.frame(p, h, 10, 0); o = np.full((len(d["y"]), 5), np.nan)
            for f, fn in enumerate(X.FN):
                g = X.fit[fn]["spans"][name]; a, b, r = g["mix"]; i = d["fam"] == f; s = np.sqrt(h*(a*d["fast"][i]+b*d["medium"][i]+(1-a-b)*d[r][i])); o[i] = np.array(g["z"])*s[:, None]
            k = np.isfinite(d["y"]); print(name, "left", dl, "sold", len(sold), "n", int(k.sum()), "in-sample held", X.held(d, o, k), "ends removed %", round(100*float(np.mean(np.isclose(0, 0) & (d["y"][k] < -2))), 2), flush=True)
if "design" in sys.argv:
    G = [(a, b, r) for a in (0, .1, .2, .35, .5, .7, .9, 1) for b in (0, .15, .3, .5, .7, 1) for r in ("slow", "all") if a+b <= 1 and not (a+b == 1 and r == "all")]
    for sp, (h, st) in R.SP.items():
        d = R.frame(P, h, st, 0); m = np.isfinite(d["y"]) & (d["end"] <= np.datetime64("2024-06-30"))
        for f, fn in enumerate(X.FN):
            i = d["fam"] == f; g = {k: a[i] for k, a in d.items()}; mm = m[i]; L = []
            for a, b, r in G:
                s = np.sqrt(h*(a*g["fast"]+b*g["medium"]+(1-a-b)*g[r])); q = R.forecast(None, g["y"]/s, s, g["date"], g["end"], g["key"], 1, 1e9, range(2020, 2025)); k = mm & np.isfinite(q[:, 0]); L.append(R.pin(g["y"][k], q[k]).mean())
            fz = tuple(X.fit[fn]["spans"][sp]["mix"]); j = int(np.argmin(L)); print(sp, fn, "mine", G[j], "frozen", fz, "frozen worse by %", round(100*(L[G.index(fz)]/L[j]-1), 3), flush=True)
if "base" in sys.argv:  # weight of the stock's own share of rises, 1 day
    d = R.frame(P, 1, 3, 0); u = (d["y"] > 0).astype(float); n = len(u); res = {}
    for nm, k, mult in (("k10", 10, 1), ("k40 study count", 40, 1), ("k40 page count", 40, 3), ("group only", 1e9, 1)):
        o = np.full(n, np.nan)
        for f in range(3):
            for y in (2024, 2025, 2026):
                t0, t1 = np.datetime64(f"{y}-01-01"), np.datetime64(f"{y+1}-01-01"); F = d["fam"] == f; p = F & np.isfinite(d["y"]) & (d["end"] < t0); w = np.flatnonzero(F & (d["date"] >= t0) & (d["date"] < t1)); cn, su = (np.bincount(d["key"][p], a, minlength=P[0].shape[1]) for a in (None, u[p])); o[w] = (su[d["key"][w]]*mult+u[p].mean()*k)/(cn[d["key"][w]]*mult+k)
        m = np.isfinite(d["y"]) & (d["date"] >= X.T0); res[nm] = o[m]; print("1d usual share", nm, "Brier", round(float(((o[m]-u[m])**2).mean()), 5))
    a = np.abs(res["k40 page count"]-res["k40 study count"]); print("page less study, points: mean", round(100*a.mean(), 2), "95%", round(100*np.quantile(a, .95), 2))
