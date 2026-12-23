"""December 1-21, 2026 (never opened before in this lab): the frozen net, orders re-priced at every full hour, on hourly bars. Frozen before the read:
depths 5/7/10/14 hourly volatilities, sell after 12 hours, ranks 1-40 and 1-100, equal weights."""
from core import *
X = pd.read_parquet(HERE.parents[1]/"round19/ml_crypto/data/dec_h.parquet"); ix = pd.date_range("2026-12-01", periods=504, freq="h", tz="UTC"); cls = C.cls.to_numpy(); ex = C.exchange.to_numpy()
A = {f: np.stack([X.loc[s, f].reindex(ix).to_numpy() if s in X.index.get_level_values(0) and ex[i] == "binance" else np.full(504, np.nan) for i, s in enumerate(SYM)]) for f in ("open", "low", "close", "qv")}
dq = np.concatenate([L("dqv"), A["qv"].reshape(N, 21, 24).sum(2)], 1); cl = np.concatenate([L("close"), A["close"]], 1); r = np.clip(np.diff(np.log(cl), axis=1, prepend=np.nan), -.5, .5); v = np.sqrt(np.maximum(rsum(r**2, 720), 0)/720)
med = pd.DataFrame(dq.T).rolling(14, min_periods=10).median().shift(1).to_numpy().T; age = np.cumsum(dq > 0, 1)
for top in (40, 100):
    pn = {}; tr = []
    for m in (5, 7, 10, 14):
        p = np.zeros(504+20)
        for d in range(21):
            q = np.where(np.isfinite(A["open"][:, d*24]) & (age[:, ND+d-1] >= 30) & (med[:, ND+d] >= 2e6), med[:, ND+d], np.nan); rk = pd.Series(-q).rank().to_numpy()
            for i in np.flatnonzero((rk <= top) & (cls != "meme")):
                vv = v[i, (ND+d)*24-1]
                for h in range(24):
                    t = d*24+h; f = A["open"][i, t]*(1-m*vv)
                    if t+13 > 504 or (tr and any(a[0] == m and a[2] == i and a[1]+13 > t for a in tr[-400:])): continue
                    if A["low"][i, t] < f*.999: o = A["open"][i]; e = min(t+13, 503); x = np.append(o[t+1:e], o[e])/f; g = np.diff(np.append(1, x)); g[0] -= .0002; g[-1] -= COST[i]; p[t:t+len(g)] += g/top/4; tr.append((m, t, i, g.sum()))
        pn[m] = p
    p = sum(pn.values()); T_ = pd.DataFrame(tr, columns="m t i r".split()); dd = p[:504].reshape(-1, 24).sum(1); print(f"top {top}: December 1-21 return {dd.sum()*100:.2f}%, fills {len(T_)} on {T_.t.floordiv(24).nunique()} days, mean {T_.r.mean()*1e4:.0f}bp, win {(T_.r > 0).mean()*100:.0f}%, by depth", {int(k): (len(g), round(g.r.mean()*1e4)) for k, g in T_.groupby("m")})
    print("  by day", {int(k)+1: (len(g), round(g.r.mean()*1e4)) for k, g in T_.groupby(T_.t//24)})
print("BTC in December", round((A["close"][BTC, -1]/A["open"][BTC, 0]-1)*100, 1), "%")
