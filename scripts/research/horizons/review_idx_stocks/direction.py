"""Direction claim rebuilt with my own signals, logistic fit and scorer: python direction.py 1d 1w ..."""
import json, sys
import numpy as np, pandas as pd
import ranges as R
from data import load, ROOT
C = json.load(open(ROOT/"data/results/research/horizons/idx_choice.json"))["dir"]; T0 = np.datetime64("2024-07-01")
S0 = ["r1m", "r3m", "r12m", "d200", "vol", "slope", "vix"]; EX = ["r1d", "r1w", "hi52", "rank6", "fnet", "vchg"]; MK = ["ih200", "ih1m", "br"]
SETS = {"S0": S0, "S1": S0+EX, "S3": S0+EX+MK}
P = R.panel(); x, hold, v, ok, fam, c, tr, D = P
day = np.sqrt(x.diff().pow(2).ewm(halflife=756, min_periods=120).mean())
raw_f, raw_s = x.diff().pow(2).ewm(alpha=.06, min_periods=20).mean(), day**2
w = load(("volume", "value", "fbuy", "fsell")); val = w["value"].where(c.notna()).fillna(0)
sg = {f"r{n}": x.diff(k)/(day*k**.5) for n, k in (("1m", 21), ("3m", 63), ("12m", 252), ("1d", 1), ("1w", 5))}
sg["d200"] = (x-x.rolling(200).mean())/(day*200**.5); sg["vol"] = .5*np.log(raw_f/raw_s); sg["hi52"] = (x-x.rolling(250, min_periods=120).max())/(day*250**.5)
on = tr & (tr.rolling(20, min_periods=20).sum() >= 5)
sg["rank6"] = x.diff(126).where(on).rank(axis=1, pct=True)
sg["fnet"] = (w["fbuy"]-w["fsell"]).fillna(0).rolling(20).sum()/w["volume"].fillna(0).rolling(20).sum().where(lambda a: a > 0)
sg["vchg"] = np.log((val.rolling(20).mean()+1e6)/(val.rolling(120).mean()+1e6))
a, b = pd.read_parquet(ROOT/"data/cache/brief/index_history.parquet")["close"], pd.read_parquet(ROOT/"data/cache/brief/idx_index.parquet").set_index("date")["close"]
a.index = pd.DatetimeIndex(a.index).astype("datetime64[ns]"); b.index = pd.DatetimeIndex(b.index).astype("datetime64[ns]"); ix = np.log(pd.concat([a[a.index < b.index[0]], b]).astype(float))
print("IHSG missing on exchange days", int((~D.isin(ix.index)).sum()), "seam jump", round(float(ix.diff().loc[b.index[0]]), 4)); ix = ix.reindex(ix.index.union(D)).ffill().reindex(D)
iv = np.sqrt((ix.diff()**2).ewm(halflife=756, min_periods=120).mean()); ma = x.rolling(50).mean()
px = pd.read_parquet(ROOT/"data/cache/brief/week_daily.parquet", columns=["US10Y", "US3M", "VIX"]); px.index = pd.DatetimeIndex(px.index).astype("datetime64[ns]")
us = lambda s: s.dropna().pipe(lambda t: t.set_axis(t.index + pd.Timedelta(days=1))).reindex(D, method="ffill", limit=10)
mk = {"ih200": (ix-ix.rolling(200).mean())/(iv*200**.5), "ih1m": ix.diff(21)/(iv*21**.5), "br": ((x > ma) & on).sum(axis=1)/(ma.notna() & on).sum(axis=1), "slope": us(px["US10Y"]-px["US3M"]), "vix": us(np.log(px["VIX"]))}
def logit(X, u, lam):
    X = np.c_[np.ones(len(X)), X]; b = np.zeros(X.shape[1]); I = np.eye(len(b))*lam; I[0, 0] = 0
    for _ in range(25):
        p = 1/(1+np.exp(-X@b)); g = X.T@(p-u)/len(u)+I@b; H = (X*(p*(1-p))[:, None]).T@X/len(u)+I; s = np.linalg.solve(H, g); b -= s
        if abs(s).max() < 1e-8: break
    return b
def go(sp, tg):
    h, st = R.SP[sp]; d = R.frame(P, h, st, 0); ch = C[f"{sp}:{tg}"]; pos, key = d["pos"], d["key"]
    y = d["y"].copy()
    if tg == "beat": q = ix.to_numpy(); g = np.isfinite(y); y[g] -= q[pos[g]+h]-q[pos[g]]
    X = np.stack([(mk[k].to_numpy()[pos] if k in mk else sg[k].to_numpy()[pos, key]) for k in SETS[ch["set"]]], 1).astype(float)
    X = np.where([k == "vix" for k in SETS[ch["set"]]], X, X.clip(-6, 6)); u = (y > 0).astype(float); n = len(y); base, share, mod = (np.full(n, np.nan) for _ in range(3)); ne = min(st, h)/h
    for f in range(3):
        for yr in (2024, 2025, 2026):
            t0, t1 = np.datetime64(f"{yr}-01-01"), np.datetime64(f"{yr+1}-01-01"); F = d["fam"] == f; past = F & np.isfinite(y) & (d["end"] < t0); now = np.flatnonzero(F & (d["date"] >= t0) & (d["date"] < t1))
            sh = u[past].mean(); cnt = np.bincount(key[past], minlength=x.shape[1]); s = np.bincount(key[past], u[past], minlength=x.shape[1]); share[now] = sh
            base[now] = (s[key[now]]*ne+sh*10)/(cnt[key[now]]*ne+10); mu, sd = np.nanmean(X[past], 0), np.nanstd(X[past], 0)+1e-9; Z = np.nan_to_num((X-mu)/sd).clip(-4, 4)
            be = logit(Z[past], u[past], ch["ridge"]); mod[now] = 1/(1+np.exp(-(be[0]+Z[now]@be[1:])))
    m = np.isfinite(y) & (d["date"] >= T0) & np.isfinite(mod); half = (base+mod)/2; B = lambda p: (p[m]-u[m])**2; bb = B(base).mean(); dt = d["date"][m]
    def gain(p, r, mm=None):
        z = B(r)-B(p); lo, hi, nb = R.boot(dt, z, h); return f"{100*z.mean()/bb:.2f}[{100*lo/bb:.2f},{100*hi/bb:.2f}]"
    um = u[m].mean(); hb = lambda p: 100*((p[m] > .5) == (u[m] > 0)).mean(); t = pd.DataFrame({"dt": dt, "p": mod[m], "u": u[m], "y": y[m]})
    def auc(q):
        r = q["p"].rank(); a = q["u"] > 0; k = a.sum(); return (r[a].sum()-k*(k+1)/2)/(k*(len(q)-k)) if 0 < k < len(q) else np.nan
    g = t.groupby("dt"); A = g[["p", "u"]].apply(auc); mv = t[t.y != 0] if tg == "y" else t; A2 = mv.groupby("dt")[["p", "u"]].apply(auc)
    mvshare = mv["u"].mean()
    print(f"{sp} {tg} n={m.sum()} rise={100*um:.2f} hit={hb(half):.2f} model-alone={hb(mod):.2f} commoner={100*max(um, 1-um):.2f} | half/base {gain(half, base)} | half vs share-half {gain(half, (base+share)/2)} | share-half/base {gain((base+share)/2, base)} | model vs share {gain(mod, share)}")
    top = t["p"] >= t["p"].quantile(.9); bot = t["p"] <= t["p"].quantile(.1)
    print(f"    within-date AUC all {A.mean():.3f}, moved only {A2.mean():.3f} (rise among moved {100*mvshare:.1f}%) | rise% by p tenth", (100*t.groupby(pd.qcut(t["p"], 10, labels=False, duplicates="drop"))["u"].mean()).round(0).astype(int).tolist(),
          "| moved-only", (100*mv.groupby(pd.qcut(mv["p"], 10, labels=False, duplicates="drop"))["u"].mean()).round(0).astype(int).tolist(), "| p>.5:", int((t.p > .5).sum()), "rose", round(100*t.u[t.p > .5].mean(), 1), flush=True)
for sp in sys.argv[1:]:
    for tg in ("y", "beat"): go(sp, tg)
