"""The app's own `horizons` cut at past dates against my panel (history from 2020) with the same fitted file; then odd stocks shown."""
import json, sys
from types import SimpleNamespace
import numpy as np, pandas as pd
import ranges as R
from data import ROOT
sys.path.insert(0, str(ROOT/"src"))
from lemma.brief import data as bd
from lemma.research import stock as S, stock_horizons as sh
p = bd.official_panel(); ctx = SimpleNamespace(p={k: p[k] for k in ("raw_close", "close", "value", "volume")}, names={}); D2 = p["close"].index; del p
fit = json.load(open(ROOT/"config/horizons/idx_stock.json"))["families"]; FN = ["calm", "middle", "wild"]
if "match" in sys.argv:
    P = R.panel(); x, hold, v, ok, fam, c, tr, D = P; rng = np.random.default_rng(11); pos = D.get_indexer(D2); assert (pos >= 0).all()
    out, mis, gone, seen = [], 0, 0, 0
    for i in np.sort(rng.choice(np.arange(420, len(D2)-1), 20, replace=False)):
        d = pos[i]; F = fam[d].copy()
        for f in range(3):
            cand = np.flatnonzero((F == f) & ok.to_numpy()[d])
            for j in rng.choice(cand, 6, replace=False):
                t = x.columns[j]; seen += 1; r = S.horizons(ctx, t, int(i))
                if r is None: gone += 1; continue
                xs = x[t].iloc[:d+1]; raw = c[t].iloc[d]
                for row in r["rows"]:
                    sp = row["span"]; g = fit[FN[f]]["spans"][sp]; h = g["h"]; a, b, rest = g["mix"]
                    s = np.sqrt(h*(a*v["fast"][t]+b*v["medium"][t]+(1-a-b)*v[rest][t])).iloc[:d+1]
                    q = np.array(g["z"]); z = ((xs.shift(-h)-xs)/s).dropna()
                    if g["k"] < 1e8 and len(z) >= 30: n = len(z)/h; q = (np.quantile(z, R.Q)*n+q*g["k"])/(n+g["k"])
                    mine = raw*np.exp(q*s.iloc[-1]); w = np.log(row["hi80"]/row["lo80"]); wm = np.log(mine[4]/mine[0])
                    out.append((sp, FN[f], w/wm-1, abs(np.log(row["lo80"]/mine[0])), abs(np.log(row["hi80"]/mine[4])), raw, t, str(D[d])[:10]))
                lf = sh.family_of(0, 0, np.sqrt(sh.floored(__import__("lemma.brief.horizons", fromlist=["x"]).parts(np.log(ctx.p["close"][t].iloc[:i+1].dropna())))["slow"].iloc[-1]))[0]
                mis += lf != FN[f]
    o = pd.DataFrame(out, columns=["sp", "fam", "w", "lo", "hi", "raw", "t", "d"]); print("stock-dates", seen, "live None", gone, "other family", mis)
    big = o[o.raw >= 200]; print("width live/study-1, stocks from Rp 200:", big.groupby("sp", sort=False)["w"].describe(percentiles=[.05, .5, .95]).round(3)[["count", "5%", "50%", "95%", "min", "max"]].to_string())
    print("all prices, widths off over 10%:", o[o.w.abs() > .1].groupby("sp").size().to_dict(), "of", o.groupby("sp").size().to_dict()); print(o.reindex(o.w.abs().sort_values(ascending=False).index).head(6).round(3).to_string(index=False))
if "odd" in sys.argv:
    raw, vol = ctx.p["raw_close"], ctx.p["volume"]; n = len(D2)
    def show(t, i=None):
        i = int(np.flatnonzero(raw[t].notna().to_numpy())[-1]) if i is None else i; r = S.horizons(ctx, t, i)
        print(t, str(D2[i])[:10], "price", raw[t].iloc[i], "sessions", int(raw[t].iloc[:i+1].notna().sum()), "traded20", int((vol[t].iloc[max(0, i-19):i+1] > 0).sum()), "traded today", bool(vol[t].iloc[i] > 0), "->", None if r is None else [(q["span"], q["until"], q["lo80"], q["mid"], q["hi80"], round(q["base_up"], 2)) for q in r["rows"]])
    last = raw.iloc[-1]; a20 = (vol.iloc[-20:] > 0).sum()
    f50 = last[(last == 50) & (a20 >= 5)].index; lowr = last[(last < 50) & (a20 >= 15)].index; print("at Rp 50 with a forecast", len(f50), "under Rp 50", len(lowr))
    for t in [*f50[:3], *lowr[:2]]: show(t)
    print("suspended"); s = [t for t in raw if raw[t].notna().iloc[-1] and vol[t].iloc[-1] == 0]; sus = [t for t in s if a20[t] == 0]; half = [t for t in s if 5 <= a20[t] and (vol[t].iloc[-3:] > 0).sum() == 0]; print(len(s), "no trade today;", len(sus), "none in 20;", len(half), "stopped 3+ days with forecast"); [show(t) for t in [*sus[:2], *half[:3]]]
    print("new"); fv = raw.apply(pd.Series.first_valid_index); age = {t: n-D2.get_loc(d) for t, d in fv.items()}; new = sorted((a, t) for t, a in age.items() if a < 200); print(len(new), [k for k in new][:4]); [show(t) for _, t in new[:1]]; [show(t) for a, t in new if a >= 120][:2]
    print("ended"); [show(t) for t in ("FREN", "MFIN", "TURI", "TOYS")]
