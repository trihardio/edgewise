"""Random books with the same rule, list and turnover; index; best year; trades; one tranche alone.  luck2.py <mkt> <min value> <kind> <gate|always> <step> <first year>"""
import sys, numpy as np, pandas as pd, warnings
from feat import *; from learn import scores, picks, ybyy
from book import book, stats
warnings.filterwarnings("ignore"); m, mn, kind, gt, step, a0 = sys.argv[1], float(sys.argv[2]), sys.argv[3], sys.argv[4], int(sys.argv[5]), int(sys.argv[6]); Y0 = {"sg": 2001, "hk": 2010, "my": 2005}[m]
A = load(m); dt = pd.DatetimeIndex(A["dates"]); T = len(dt); dd, L = dead(A["c"]); C = ff(A["c"]); can = A["can"]; s0 = np.searchsorted(dt, pd.Timestamp(f"{Y0}-01-01")); yr = np.asarray(dt.year); u = yr >= a0; rng = np.random.default_rng(0); B = []; TL = []; RND = {}; K = []
for off in range(0, step, 10):
    days = np.arange(260 + off, T - 2, step); F = facts(A, days, m); R = forward(A, days, dd, L); y = yr[days]; ok = (F["traded60"] > .85) & (F["value"] > mn) & can[days] & (A["raw"][days] >= {"sg": .05, "hk": 0, "my": .1}[m])
    if "known" in A: ok &= A["known"][days]
    lr = np.zeros(T)
    for i in range(len(days)): w = ok[i]; a = days[i] + 1; b = days[i + 1] + 1 if i + 1 < len(days) else T - 1; p = C[a:b + 1, w] / C[a, w]; e = np.nanmean(p, 1); lr[a + 1:b + 1] = np.nan_to_num(e[1:] / e[:-1] - 1)
    ix = np.cumprod(1 + lr); g = ix > pd.Series(ix).rolling(200, 1).mean().to_numpy(); g = g if gt == "gate" else None
    S, W = scores(F, np.where(ok, R, np.nan), ok & np.isfinite(R), y, Y0, kind); r, tn, tl = book(C, can, A["buy"], A["sell"], picks(np.where(ok, S, np.nan), days, 20, 2.5, g), dd, L, s0); B.append(r); TL += tl; K.append(250 * tn[u].mean())
    for k in range(30):
        U = rng.random(ok.shape); q = min(1, K[-1] * step / 250 * 1.0)
        for i in range(1, len(days)): keep = rng.random(ok.shape[1]) > q * .6; U[i, keep] = U[i - 1, keep]
        rr, tn, _ = book(C, can, A["buy"], A["sell"], picks(np.where(ok, U, np.nan), days, 20, 2.5, g), dd, L, s0); RND.setdefault(k, []).append((rr, 250 * tn[u].mean()))
r = np.mean(B, 0); q = stats(r[u]); f = lambda q: {k: round(float(v), 2) for k, v in q.items()}; print(m, mn, kind, gt, step, "book", f(q), "each start day", [round(float(stats(b[u])["cagr"]), 1) for b in B], "turnover", np.round(np.mean(K), 1))
z = [stats(np.mean([x[0] for x in v], 0)[u]) for v in RND.values()]; print("30 random books: mean", round(np.mean([x["cagr"] for x in z]), 1), "best", round(max(x["cagr"] for x in z), 1), "sharpe mean", round(np.mean([x["sharpe"] for x in z]), 2), "best", round(max(x["sharpe"] for x in z), 2), "turnover", round(np.mean([x[1] for v in RND.values() for x in v]), 1))
yy = ybyy(r[u], dt[u]); rest = r[u & (yr != yy.idxmax())]; print("without best year", yy.idxmax(), round(float(stats(rest)["cagr"]), 1)); t = pd.DataFrame(TL, columns=["a", "b", "j", "r"]); t = t[yr[t.a] >= a0]; x = np.sort(t.r)[::-1]; print("trades", len(t), "win %", round(100 * (t.r > 0).mean(), 1), "mean %", round(100 * t.r.mean(), 1), "without best 1%", round(100 * x[len(x) // 100:].mean(), 1), "median days", (t.b - t.a).median(), "names", t.j.nunique(), "entry days", t.a.nunique(), "biggest %", (100 * x[:5]).round(0).tolist())
print("cost a side % median", round(100 * float(np.median(A["buy"][t.a, t.j])), 2), "order of US$2,500 (at 4 tranches) as % of a day", round(100 * float(np.median(2500 * {"sg": 1.3, "hk": 7.8, "my": 4.3}[m] / rmean(np.nan_to_num(A["val"]), 60)[t.a, t.j])), 2)); print("most held", pd.Series(A["codes"][t.j]).value_counts().head(8).to_dict()); print((W.iloc[:, [0, -1]].T * 100).round(1).to_string())
