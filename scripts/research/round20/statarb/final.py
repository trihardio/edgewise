"""Crash Net, the claim: each year the version with the best Sharpe on all earlier years (384 versions), chained 2021-01 to 2026-11, 1x = every order filled at once."""
from core import *
from grid import st, yrs
V = pd.read_parquet(D/"net_versions.parquet"); X = V.to_numpy(float); names = list(V); Lw = pd.read_parquet(D/"net_lows.parquet").to_numpy(); s0 = 60; sr = lambda x: x.mean(0)/np.maximum(x.std(0), 1e-9)*365**.5
d = np.zeros(ND); w = np.zeros(ND); pk = {}
for y in range(2021, 2027): tr = (DYR < y) & (np.arange(ND) >= s0); j = int(np.argmax(sr(X[tr]))); m = DYR == y; d[m] = X[m, j]; w[m] = Lw[m, j]; pk[y] = names[j]
j27 = int(np.argmax(sr(X[s0:]))); print("choice for 2027:", names[j27]); k = DYR >= 2021; x = d[k]; print("claim", np.round(st(x), 2), yrs(d, 2021), "worst intraday mark", round(w.min()*100, 1), "% on", str(days[np.argmin(w)])[:10], "days traded", int((x != 0).sum()))
pd.DataFrame({"date": days[k].strftime("%Y-%m-%d"), "ret": np.round(x, 8)}).to_csv(HERE/"returns_crash_net.csv", index=False)
o = L("open")[BTC].astype(float)[::24]; b = np.append(o[1:]/o[:-1]-1, 0)[k]; a = np.load(D/"alt.npy").reshape(-1, 24).sum(1)[k]
for n, z in (("BTC", b), ("altcoin index", np.expm1(a))): f = x.std()/z.std(); print(f"{n} held at the same volatility ({f:.2f}x): {st(z*f)[0]:.1f}% a year, Sharpe {st(z)[1]:.2f}; correlation {np.corrcoef(x, z)[0, 1]:.2f}")
Z = np.stack([np.ones(len(x)), b, np.expm1(a)], 1); q, *_ = np.linalg.lstsq(Z, x, rcond=None); e = x-Z@q; se = np.sqrt(np.diag(np.linalg.inv(Z.T@Z))*e.var()); print("alpha a year after BTC and altcoin moves", round(q[0]*36500, 1), "% t", round(q[0]/se[0], 1), "betas", np.round(q[1:], 3))
s = pd.Series(x, days[k]); top = s.nlargest(20); print("best 5 days", {str(i)[:10]: round(v*100, 1) for i, v in top[:5].items()}, "without best 5/10/20 days a year:", [round(st(s.drop(top.index[:n]).to_numpy())[0], 1) for n in (5, 10, 20)])
rng = np.random.default_rng(0); B = 30
for lev in (1, 1.5, 2, 3):
    c, sh, dd = st(x*lev); hl = 0; neg = 0
    for r in range(2000): i = (rng.integers(0, len(x), len(x)//B+1)[:, None]+np.arange(B)).ravel()[:len(x)] % len(x); eq = np.cumprod(1+x[i]*lev); mdd = (1-eq/np.maximum.accumulate(eq)).max(); hl += mdd >= .5; neg += np.prod(1+x[i][:365]*lev) < 1
    print(f"{lev}x: {c:.1f}% a year, drawdown {dd:.1f}%, worst intraday mark {w.min()*lev*100:.0f}%, chance of a 50% fall in 6 years {hl/20:.1f}%, of a losing year {neg/20:.0f}%")
