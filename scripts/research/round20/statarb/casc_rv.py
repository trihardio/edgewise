"""After a cascade bar (10 or more coins 5 volatilities down inside 15 minutes): inside the market, do the most oversold beat the least oversold? Taker, dollar-neutral."""
from fnet import *
E_ = pd.read_parquet(D/"events15.parquet"); a = E_[(E_.sd == 1) & (E_.move >= 5) & ~E_.meme]; n = a.groupby("t").size(); t_ = n[n >= 10].index.to_numpy(); ev = [t_[0]]
for t in t_:
    if t-ev[-1] >= 16: ev.append(t)
ev = np.array([t for t in ev if t < T4-200]); print(len(ev), "cascades 4h apart on", len(np.unique(ev//96)), "days"); H = (4, 16, 48, 96); K = len(ev)
ids = coins(100); Z = {q: np.full((len(ids), K), np.nan) for q in ("fall", "resid", "d1", "now")}; F_ = {h: np.full((len(ids), K), np.nan) for h in H}; B1 = L("beta_btc"); b15 = np.load(D/"btc15.npy")
for a, i in enumerate(ids):
    d = bars(i); o = d.open.to_numpy(); c = pd.Series(d.close.to_numpy()).ffill().to_numpy(); u = U[i, ev//96] & np.isfinite(o[ev+1]); v = TV[i, ev//96]; e = o[ev+1]
    Z["fall"][a] = np.where(u, (e/o[ev-3]-1)/v, np.nan); Z["now"][a] = np.where(u, e/o[ev-3]-1, np.nan); Z["resid"][a] = np.where(u, (e/o[ev-3]-1)-B1[i, ev//96]*(b15[ev+1]/b15[ev-3]-1), np.nan); Z["d1"][a] = np.where(u, e/o[ev-95]-1, np.nan)
    for h in H: x = o[ev+1+h]; F_[h][a] = np.where(np.isfinite(x), x, c[ev+h])/e-1
y = YR[ev//4]; co = COST[ids]
for s in Z:
    for h in H:
        for nn in (10, 20):
            p = []
            for k in range(K): z = Z[s][:, k]; m = np.flatnonzero(np.isfinite(z) & np.isfinite(F_[h][:, k])); r = m[np.argsort(z[m])]; lo, hi = r[:nn], r[-nn:]; p.append((F_[h][lo, k].mean()-F_[h][hi, k].mean()-2*co[lo].mean()-2*co[hi].mean())/2 if len(m) >= 2.5*nn else np.nan)
            p = pd.Series(p); g = p.groupby(y).mean(); log([("cascade_rv", f"{s} h{h/4} n{nn}", "", round(p.mean()*1e4), round(p.mean()/p.std()*p.count()**.5, 2), "", int(p.count()), " ".join(f"{str(q)[2:]}:{w*1e4:.0f}" for q, w in g.items()))]); print(f"{s:6s} {h/4:4.0f}h n{nn} per event {p.mean()*1e4:5.0f}bp med {p.median()*1e4:5.0f} t {p.mean()/p.std()*p.count()**.5:4.1f} | "+" ".join(f"{str(q)[2:]}:{w*1e4:.0f}" for q, w in g.items()))
