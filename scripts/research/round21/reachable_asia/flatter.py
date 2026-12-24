"""How much do missing dead names flatter? The plain list, last year's losers, near-high names: all names against names alive at the end. Then Sydney's tax-loss dates.  flatter.py"""
import numpy as np, pandas as pd, warnings
from feat import *
warnings.filterwarnings("ignore")
for m, mn, px in (("sg", 1e5, .05), ("au", 2e5, .05)):
    A = load(m); dt = pd.DatetimeIndex(A["dates"]); T = len(dt); dd, L = dead(A["c"]); C = ff(A["c"]); v = rmean(np.nan_to_num(A["val"]), 60); tr = rmean(A["can"].astype("float32"), 60); U = (v > mn) & (tr > .85) & (A["raw"] >= px); days = np.arange(260, T - 2, 20); R = forward(A, days, dd, L); per = 12.5; al = dd < 0
    hi = np.stack([np.nanmax(C[max(0, t - 249):t + 1], 0) for t in days]); F = {"list": np.zeros_like(R), "worst fifth of the last year": -(C[days] / C[days - 250]), "best fifth of the last year": C[days] / C[days - 250], "nearest the year high": C[days] / hi}; print(m, "names alive at the end", round(100 * float(al[U.any(0)].mean())), "% of those ever liquid")
    for k, f in F.items():
        o = []
        for sel in (np.ones(len(al), bool), al):
            x = []
            for i in range(len(days)):
                j = np.where(U[days[i]] & np.isfinite(R[i]) & np.isfinite(f[i]) & sel)[0]
                if len(j) > 25: x.append(R[i, j[f[i, j] >= np.quantile(f[i, j], .8)] if k != "list" else j].mean())
            o.append(100 * per * np.mean(x))
        print(f"   {k:30s} all names {o[0]:6.1f} % a year, only today's names {o[1]:6.1f}, flattered by {o[1] - o[0]:5.1f}")
    if m == "au":
        yr = np.asarray(dt.year); out = []
        for Y in range(1998, 2020):
            e = np.searchsorted(dt, pd.Timestamp(f"{Y}-07-01")) - 1  # last session of June
            for a, b in ((-15, 0), (-8, 5), (-5, 10), (-3, 20), (0, 20), (0, 40)):
                t = e + a; s = t - 1; u = U[s] & A["can"][t]; ly = C[s] / C[max(s - 230, 0)]; z = e + b
                for nm, w in (("list", u), ("losers", u & (ly < np.nanquantile(ly[u], .1))), ("losers alive", u & al & (ly < np.nanquantile(ly[u & al], .1))), ("losers over A$1m", u & (v[s] > 1e6) & (ly < np.nanquantile(ly[u & (v[s] > 1e6)], .1)))):
                    r = C[z, w] / C[t, w] - 1; dy = (dd[w] >= 0) & (dd[w] < z); r = np.where(dy, (1 + r) * (1 - L[w]) - 1, r); out.append((Y, f"{a:+d} to {b:+d}", nm, r.mean(), r.mean() - (A["buy"][t, w] + A["sell"][z, w]).mean()))
        q = pd.DataFrame(out, columns=["Y", "win", "who", "gross", "net"]); base = q[q.who == "list"].set_index(["Y", "win"]).gross; q["ex"] = q.gross - base.reindex(pd.MultiIndex.from_frame(q[["Y", "win"]])).to_numpy(); s = q.groupby(["win", "who"]); print("Sydney around 30 June, 22 years, %"); print(pd.DataFrame({"gross": s.gross.mean() * 100, "net": s.net.mean() * 100, "t net": s.net.mean() / s.net.std() * 22**.5, "up years": s.net.apply(lambda x: (x > 0).sum()), "over list": s.ex.mean() * 100, "t over": s.ex.mean() / s.ex.std() * 22**.5, "net 2009+": q[q.Y >= 2009].groupby(["win", "who"]).net.mean() * 100}).round(1).to_string())
open(D / "trials_count.txt", "a").write("flatter 4\nsydney tax dates 24\n")
