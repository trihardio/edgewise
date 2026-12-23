import numpy as np, pandas as pd, json, sys
import ranges as R, stress as X
from data import ROOT
P = X.P; x, hold, v, ok, fam, c, tr, D = P; T = tr.to_numpy(); lv = c.apply(pd.Series.last_valid_index); g = lv[lv < D[-10]]
for sp, h, st in (("1d", 1, 3), ("1w", 5, 4), ("1m", 21, 5), ("3m", 63, 10), ("1y", 252, 10), ("3y", 756, 10)):
    d = R.frame(P, h, st, 0); k = np.isfinite(d["y"]); K = x.columns.to_numpy()[d["key"]]; rm = np.array([D.get_loc(g[t]) if t in g else 10**9 for t in x.columns])[d["key"]]; cut = k & (d["pos"]+h > rm); hair = cut & ~np.isin(K, list(R.GONE_OK))
    s = f"{sp} removed before outcome {100*cut.sum()/k.sum():.3f}% of which 90% loss applied {hair.sum()} rows {sorted(set(K[hair]))[:6]}"
    if sp in R.SP:
        d, q, m = X.run(P, sp, 0); e = d["pos"]+h; e = np.minimum(e, len(D)-1); cum = np.vstack([np.zeros(T.shape[1]), T.cumsum(0)]); dead = m & (cum[e+1, d["key"]]-cum[np.maximum(d["pos"]+1, e-19), d["key"]] == 0) & (h >= 20)
        inn = (d["y"] >= q["m"][:, 0]) & (d["y"] <= q["m"][:, 4]); s += f" | stuck 20+ sessions at the end {100*dead.sum()/m.sum():.2f}%, held if each is a miss {100*(inn & ~dead)[m].mean():.1f}"
    print(s, flush=True)
sys.path.insert(0, str(ROOT/"src"))
from types import SimpleNamespace
from lemma.brief import data as bd
from lemma.research import stock as S
p = bd.official_panel(); ctx = SimpleNamespace(p={k: p[k] for k in ("raw_close", "close", "value", "volume")}, names={}); del p
n = 0; bad = []; same = []; wide = []; stop = []; dead = []
for t in ctx.p["raw_close"]:
    ix = np.flatnonzero(ctx.p["raw_close"][t].notna().to_numpy())
    if not len(ix): continue
    r = S.horizons(ctx, t, int(ix[-1]))
    if r is None: continue
    if ix[-1] < len(ctx.p["raw_close"])-1: dead.append(t); continue
    n += 1; q = {a["span"]: a for a in r["rows"]}
    if q["1d"]["lo80"] == q["1d"]["hi80"]: same.append(t)
    if ctx.p["volume"][t].iloc[-1] == 0: stop.append(t)
    if "3y" in q and (q["1y"]["lo80"] < q["3y"]["lo80"] or q["1y"]["hi80"] > q["3y"]["hi80"]): bad.append((t, r["price"], q["1y"]["lo80"], q["1y"]["hi80"], q["3y"]["lo80"], q["3y"]["hi80"]))
    if "1y" in q and q["1y"]["hi80"]/q["1y"]["lo80"] > 20: wide.append((t, r["price"], q["1y"]["lo80"], q["1y"]["hi80"]))
print("live today", n, "| 1y range wider than 3y on a side", len(bad), bad[:6], "| 1d one price", len(same), same[:6], "| no trade today", len(stop), stop, "| 1y top over 20x bottom", len(wide), wide[:5], "| delisted names still given a forecast", dead)
