"""Stress and luck checks on the fixed Year-High Leaders rule (floor 3, 0.95, not bear). Means over five random orders."""
import sys, time
import numpy as np, pandas as pd
from yhl import *
S = "2013-01-02"; F = feat(); C = Z["C"]; s, ex = signals(); lab, br = gates(); NS = 5
def go(name, sig=s, e=ex, **k):
    M = pd.concat([run(sig, e, seed=q, start=k.get("start", S), **{a: b for a, b in k.items() if a != "start"}) for q in range(NS)], axis=1); st = [stats(M[c])["cagr"] for c in M]; a = M.mean(axis=1)
    q = stats(a); print(f"{name:42s} each {min(st):5.1f} to {max(st):5.1f} | mean {q['cagr']:5.1f} sharpe {q['sharpe']:.2f} fall {q['dd']:.1f}", flush=True); return a
t0 = time.time(); base = go("as written"); print(round(time.time() - t0), "s")
go("double costs", cost=2.); go("triple costs", cost=3.); go("one session late", late=1); go("filled at the next close", fill="close"); go("from 2015 (real opens)", start="2015-01-02")
go("volume cap 2%", cap=.02); go("Rp 1bn account", eq0=1e9); go("floor 5bn a day", sig=s & (F["val20"] >= 5e9)); go("gate none", sig=signals(gate="none")[0])
# luck: same number of names a day, same exits, stop and gate, other stocks
with np.errstate(invalid="ignore"):
    liq = (F["val20"] >= 1e9) & (F["m200"] > 0); up = liq & (F["m50"] > F["m200"]) & (C > F["m50"]) & (F["roc5"] < 20); high = up & (F["near"] >= .95); weak = high & (F["strength"] < 3); pos = high & (F["strength"] > 1)
g = (lab >= 0)[:, None]; four = np.array([len(x) == 4 for x in SYM]); n = s.sum(1)
def thin(pool, seed):
    r = np.random.default_rng(seed); o = np.zeros_like(pool); pool = pool & g & four
    for t in np.flatnonzero(n):
        w = np.flatnonzero(pool[t]);
        if len(w): o[t, r.choice(w, min(n[t], len(w)), False)] = True
    return o
for nm, pool in (("random near-high", high), ("random near-high, strength under 3", weak), ("random uptrend", up), ("random liquid", liq)):
    M = [stats(run(thin(pool, 100 + q), ex, seed=q, start=S)) for q in range(NS)]; print(f"{nm:42s}", [float(m["cagr"]) for m in M], "sharpe", round(float(np.mean([m["sharpe"] for m in M])), 2), "fall", round(float(np.mean([m["dd"] for m in M])), 1), flush=True)
# market exposure
x = pd.Series(Z["X"], DAY).pct_change()[S:]; ew = pd.Series(np.nan, DAY)
ret = pd.DataFrame(C).ffill(limit=5).pct_change(fill_method=None).to_numpy(); q = np.where(np.roll(liq, 1, 0) & np.isfinite(ret), ret, np.nan); ew = pd.Series(np.nanmean(np.clip(q[1:], -.5, .5), axis=1), DAY[1:])[S:]
for nm, m in (("IHSG price", x), ("equal-weight liquid", ew)):
    b = base.cov(m) / m.var(); al = (base - b * m).mean() * 242; te = (base - b * m).std() * np.sqrt(242); print(nm, stats(m), "beta", round(b, 2), "alpha a year", round(100 * al, 1), "t", round(al / te * np.sqrt(len(m) / 242), 2))
