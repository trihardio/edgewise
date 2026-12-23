"""15-minute spikes: every bar where the high (low) is at least 3.5 hourly volatilities above (below) its open, with the next 24 hours of bars.
Orders are assumed to be placed at the bar's open. events15.parquet = facts, paths15.npy = [event, 96 bars, (open, high, low)] relative to that open."""
from core import *
import sys
sys.path[:0] = [str(HERE.parents[1]/"round16/p2_data")]
import panel
ix = pd.date_range("2019-12-01", "2026-12-01", freq="15min", inclusive="left", tz="UTC").as_unit("us"); T4 = len(ix); U = uni(100)
def bars(i):
    d = pd.read_parquet(panel.HERE/C.exchange[i]/"15m"/f"{C.symbol[i]}.parquet", columns=["open", "high", "low", "close", "quote_volume"]); d.index = d.index.as_unit("us"); d = d[~d.index.duplicated()]
    d = d[(d.index >= pd.Timestamp(C.first_traded_bar[i])) & (d.index < pd.Timestamp(C.last_traded_bar[i])+pd.Timedelta(hours=1))]; return d.reindex(ix)
def tv():
    r = np.clip(L("r"), -.5, .5); v = np.sqrt(np.maximum(rsum(r**2, 720), 0)/720); return np.concatenate([np.full((N, 1), np.nan), v[:, 23:-1:24]], 1).astype(np.float32)   # [coin, day], hours up to the day's start
if __name__ == "__main__":
    V = tv(); save("tv", V); s = np.zeros(T4); n = np.zeros(T4); ev = []; pa = []; fund = L("fund", "r"); U60 = uni(60)
    for i in range(N):
        if not U[i].any(): continue
        d = bars(i); o, h, l, c = (d[k].to_numpy(np.float64) for k in ("open", "high", "low", "close")); q = d.quote_volume.to_numpy()
        rr = np.append(np.nan, np.log(c[1:]/c[:-1])); u6 = np.repeat(U60[i], 96) & np.isfinite(rr) & (i not in (BTC, ETH)); s[u6] += np.clip(rr[u6], -.3, .3); n[u6] += 1
        if i == BTC: np.save(D/"btc15.npy", o)
        v = np.repeat(V[i], 96); up, dn = h/o-1, 1-l/o; u = np.repeat(U[i], 96)
        lc = np.log(pd.Series(c).ffill().to_numpy()); lag = lambda k, t: lc[t-1]-lc[np.maximum(t-1-k, 0)]
        for sd, m in ((-1, up), (1, dn)):
            t = np.flatnonzero(u & (m >= 3.5*v) & (m >= .015)); t = t[(t > 3000) & (t < T4-100)]
            if not len(t): continue
            w = t[:, None]+np.arange(97); p = np.stack([o[w], h[w], l[w]], 2)/o[t][:, None, None]; cc = pd.Series(c).ffill().to_numpy()[w]/o[t][:, None]; bad = ~np.isfinite(p[:, :, 0]); p[bad] = np.repeat(cc[bad][:, None], 3, 1)
            fh = np.asarray(fund[i]); ff = np.cumsum(np.nan_to_num(fh)); hr = t//4
            ev.append(pd.DataFrame(dict(i=i, t=t, sd=sd, move=m[t]/v[t], v=v[t], r1=lag(1, t), r4=lag(4, t), r16=lag(16, t), r96=lag(96, t), r672=lag(672, t), f24=ff[hr-1]-ff[hr-25], fn24=ff[np.minimum(hr+24, T-1)]-ff[hr], fn4=ff[np.minimum(hr+4, T-1)]-ff[hr], fn1=ff[np.minimum(hr+1, T-1)]-ff[hr], q=q[t], clast=c[t]/o[t]-1))); pa.append(p[:, 1:].astype(np.float32))
    E_ = pd.concat(ev, ignore_index=True); P = np.concatenate(pa); a = s/np.maximum(n, 1); np.save(D/"alt15.npy", a); A = np.concatenate([[0], np.cumsum(a)]); t = E_.t.to_numpy(); b = np.load(D/"btc15.npy")
    E_["alt0"] = a[t]; E_["alt1"] = a[t-1]; E_["alt4"] = A[t]-A[t-4]; E_["alt96"] = A[t]-A[t-96]; E_["n"] = pd.Series(t*10+E_.sd).map((t*10+E_.sd).value_counts()).to_numpy(); E_["meme"] = (C.cls.to_numpy() == "meme")[E_.i]; q = L("dqv"); rk = pd.DataFrame(q.T).rolling(14, min_periods=10).median().shift(1).rank(axis=1, ascending=False).to_numpy().T; E_["rk"] = rk[E_.i, t//96]; E_["age"] = np.cumsum(q > 0, 1)[E_.i, t//96]
    for h in (1, 4, 16, 96): E_[f"btc{h}"] = b[np.minimum(t+1+h, T4-1)]/b[t+1]-1
    k = np.argsort(t, kind="stable"); E_.iloc[k].reset_index(drop=True).to_parquet(D/"events15.parquet"); np.save(D/"paths15.npy", P[k]); print(len(E_), E_.sd.value_counts().to_dict(), P.shape)
