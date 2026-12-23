"""Deep resting bids, distance in hourly-volatility units, and what is known when the order is placed. 1h bars, exit market at the open H-1 hours after the fill bar."""
from core import *
U = np.repeat(uni(100), 24, 1) & (C.cls.to_numpy() != "meme")[:, None]; o, l, h = L("open"), L("low"), L("high"); day = np.arange(T)//24; r = L("r"); alt = np.load(D/"alt.npy")
tv = np.sqrt(np.maximum(rsum(np.clip(r, -.5, .5)**2, 720), 0)/720).astype(np.float32); tv = np.concatenate([np.full((N, 1), np.nan, np.float32), tv[:, :-1]], 1)   # hourly vol known at the open
q = L("dqv"); med = pd.DataFrame(q.T).rolling(14, min_periods=10).median().shift(1); rk = med.rank(axis=1, ascending=False).to_numpy().T; age = np.cumsum(q > 0, 1); R24 = rsum(r, 24).astype(np.float32); R4 = rsum(r, 4).astype(np.float32); R168 = rsum(r, 168).astype(np.float32); F24 = rsum(L("fund"), 24).astype(np.float32); sh = lambda a, i, t: a[i, t-1]
out = []
for m in (5, 7, 10, 14):
    for sd in (1, -1):
        dd = np.clip(m*tv, .02, .4); px = o*(1-sd*dd); f = U & ((l < px*.999) if sd > 0 else (h > px*1.001)) & np.isfinite(tv); i, t = np.nonzero(f); k = (t > 800) & (t < T-30); i, t = i[k], t[k]; p = px[i, t]
        e = dict(m=m, sd=sd, i=i, t=t, d=dd[i, t], sig=tv[i, t], rk=rk[i, t//24], age=age[i, t//24], r4=sh(R4, i, t), r24=sh(R24, i, t), r168=sh(R168, i, t), f24=sh(F24, i, t), altnow=alt[t], alt24=np.array([alt[a-24:a].sum() for a in t]), n=pd.Series(t).map(pd.Series(t).value_counts()).to_numpy())
        for H in (1, 2, 5, 13, 25): e[f"x{H-1}"] = sd*(o[i, t+H]/p-1)-.0002-COST[i]; e[f"b{H-1}"] = sd*(o[BTC, t+H]/o[BTC, t+1]-1)
        out.append(pd.DataFrame(e))
E_ = pd.concat(out); E_.to_parquet(D/"wick2.parquet", index=False)
def m_(q, c): a = q.dropna(subset=[c]); g = a.groupby(a.t//24)[c].mean(); return f"{a[c].mean()*1e4:5.0f}/{g.mean()*1e4:4.0f}({g.mean()/g.std()*len(g)**.5:4.1f},{len(g)})"
for (m, sd), q in E_.groupby(["m", "sd"]):
    print(m, "buy" if sd > 0 else "sell", len(q), "dist", round(q.d.median(), 3), " ".join(f"H{H} {m_(q, f'x{H}')}" for H in (0, 1, 4, 12, 24)), "| x1 by yr", " ".join(f"{str(y)[2:]}:{g.mean()*1e4:.0f}" for y, g in q.x1.groupby(YR[q.t])))
