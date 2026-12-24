"""Singapore checks: dividends against Yahoo, today's names only, order size, one more day of delay, the index with dividends."""
import sys, numpy as np, pandas as pd, warnings
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parents[1] / "round20/us_arb")); import yh; yh.H = H / "data/yh"
from feat import *; from learn import scores, picks, ybyy
from book import book, stats
warnings.filterwarnings("ignore"); Z = np.load(D / "sg_panel.npz", allow_pickle=True); A = load("sg"); dt = pd.DatetimeIndex(A["dates"]); T = len(dt); dd, L = dead(A["c"]); C = ff(A["c"]); can = A["can"]; Y0 = 2001; s0 = np.searchsorted(dt, pd.Timestamp("2001-01-01")); yr = np.asarray(dt.year)
print("codes given to a second company", sum("#" in c for c in A["codes"]))
c0, da = ff(Z["c"]), Z["divadj"]; v = np.nan_to_num(A["val"][-250:]).mean(0); liq = np.argsort(-v)[:70]; rows = []
for j in liq:
    y = yh.day(A["codes"][j].split("#")[0] + ".SI", pause=.2)
    if y is None or len(y) < 1500: continue
    y = y[y.index >= "2012-01-01"]; true = (y["div"] / y.close.shift()).sum(); a = max(np.searchsorted(dt, y.index[0]), 1); mine = -np.log(da[a, j]) if da[a, j] > 0 else np.nan
    n = len(y) / 250; i = np.searchsorted(dt, y.index[0]); px = (c0[-1, j] / c0[i, j]) / (y.close.iloc[-1] / y.close.iloc[0]); rows.append((A["codes"][j], true / n * 100, mine / n * 100, px))
q = pd.DataFrame(rows, columns=["code", "yahoo", "proxy", "px"]); print("dividend yield % a year since 2012, Yahoo against the ex-day gap:", len(q), "names, mean", q.yahoo.mean().round(2), "/", q.proxy.mean().round(2), "median", q.yahoo.median().round(2), "/", q.proxy.median().round(2), "corr", round(q.yahoo.corr(q.proxy), 2), "| price path ratio 5-50-95%", q.px.quantile([.05, .5, .95]).round(2).tolist())
res = {}
def run(tag, C=C, sel=None, delay=0, L=L, buy=A["buy"], sell=A["sell"], n=20, keepP=None):
    out = []
    for off in (0, 10, 20, 30):
        if keepP is not None and off in keepP: P, days = keepP[off]
        else:
            days = np.arange(260 + off, T - 2, 40); F = facts(A, days, "sg"); R = forward(A, days, dd, L); y = yr[days]; ok = (F["traded60"] > .85) & (F["value"] > 1e5) & can[days] & (A["raw"][days] >= .05)
            if sel is not None: ok &= sel[None]
            lr = np.zeros(T)
            for i in range(len(days)): u = ok[i]; a = days[i] + 1; b = days[i + 1] + 1 if i + 1 < len(days) else T - 1; p = C[a:b + 1, u] / C[a, u]; e = np.nanmean(p, 1); lr[a + 1:b + 1] = e[1:] / e[:-1] - 1
            ix = np.cumprod(1 + lr); g = ix > pd.Series(ix).rolling(200, 1).mean().to_numpy(); S, _ = scores(F, np.where(ok, R, np.nan), ok & np.isfinite(R), y, Y0, "ret"); P = picks(np.where(ok, S, np.nan), days, n, 2.5, g)
            if keepP is not None: keepP[off] = (P, days)
        r, tn, tl = book(C, can, buy, sell, {d + delay: p for d, p in P.items()}, dd, L, s0); out.append(r); res.setdefault(tag, []).extend((off, *x) for x in tl)
    r = np.mean(out, 0)[yr >= 2003]; s = stats(r); print(f"{tag:36s}", {k: round(float(v), 2) for k, v in s.items()}, flush=True); return r
K = {}; base = run("40 100000 ret gate", keepP=K); run("one more day of delay", delay=1, keepP=K); run("three more days", delay=3, keepP=K); run("price only", C=ff(Z["c"]), keepP=K); run("ended names to zero", L=np.where(dd >= 0, 1, 0).astype("float32"), keepP=K)
run("only names alive today", sel=dd < 0); run("10 names", n=10); run("40 names", n=40)
t = pd.DataFrame(res["40 100000 ret gate"], columns=["off", "a", "b", "j", "r"]); print("trades", len(t), "win %", round(100 * (t.r > 0).mean(), 1), "mean %", round(100 * t.r.mean(), 2), "median days", (t.b - t.a).median(), "names", t.j.nunique(), "entry days", t.a.nunique(), "exit days", t.b.nunique())
V = rmean(np.nan_to_num(A["val"]), 60); sz = 130000 / 80 / V[t.a, t.j]; print("order of S$1,625 as share of a day's trading: median", round(100 * float(np.median(sz)), 2), "% 95th", round(100 * float(np.quantile(sz, .95)), 2), "%; entry cost % median", round(100 * float(np.median(A["buy"][t.a, t.j])), 2), "exit", round(100 * float(np.median(A["sell"][t.b, t.j])), 2)); print("most bought", pd.Series(Z["names"][t.j]).value_counts().head(12).to_dict())
e = yh.day("ES3.SI"); e = e.adj.reindex(dt).ffill().pct_change().fillna(0); e = e.where(e.abs() < .2, 0); f = e[yr >= 2003]; print("STI fund with dividends from", yh.day("ES3.SI").index[0].date(), {k: round(float(v), 2) for k, v in stats(f[f.index >= "2009-01-01"]).items()}, "book 2009+", {k: round(float(v), 2) for k, v in stats(base[dt[yr >= 2003] >= "2009-01-01"]).items()}, "corr weekly", round(pd.Series(base, index=f.index).resample("W").sum().corr(f.resample("W").sum()), 2))
print("in the market % of days", round(100 * float((np.abs(base) > 1e-9).mean()), 0))
