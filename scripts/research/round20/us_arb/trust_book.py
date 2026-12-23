"""Slot book on crypto trusts, hedged 1:1 with the coin perp. Signal close t, trade close t+1. Forecast: pooled ridge refitted each quarter on closed 5-day labels, or a plain formula."""
from trust import *
z = pd.read_pickle(D / "trust.pkl"); L, P, C, Hi, Lo, V = (z[k].drop(columns=["GAVA", "GXRP", "GDOG"]) for k in ("L", "P", "C", "H", "Lo", "V")); ix = L.index; T, N = L.shape
bad = L.diff().abs() > .5; L = L.where(~bad)                                         # a printed jump of 65%+ in a day against its own coin: split or bad print, not tradable
hh, ll, cc = np.log(Hi), np.log(Lo), np.log(P); eta = (hh + ll) / 2; s2 = (4 * (cc - eta) * (cc - eta.shift(-1))).shift(1).rolling(120, min_periods=40).mean()
spr = np.sqrt(s2.clip(lower=0)).clip(.002, .15); cost = spr / 2 + .0005 + .0007; usd = (P * V).rolling(20, min_periods=10).median()
rt, rc = P.pct_change(fill_method=None), C.pct_change(fill_method=None); rt = rt.where(~bad, rc)
F = {f"d{n}": L - L.rolling(n, min_periods=max(3, n // 2)).mean() for n in (5, 20, 60)}; F["c1"] = L.diff(); F["k5"] = np.log(C).diff(5); F["lv"] = L - L.rolling(250, min_periods=60).mean()
def fc(h=5, a=20.):
    y = (L.shift(-1 - h) - L.shift(-1)).clip(-.3, .3); X = np.stack([f.to_numpy() for f in F.values()], 2); X = np.clip(X, -.6, .6); ok = np.isfinite(X).all(2); Y = y.to_numpy(); out = np.full((T, N), np.nan); q = ix.to_period("Q")
    for p in q.unique():
        te = np.flatnonzero(q == p); tr = np.zeros((T, N), bool); tr[:max(0, te[0] - h - 1)] = True; tr &= ok & np.isfinite(Y)
        if tr.sum() < 800: continue
        A = X[tr]; s = A.std(0); A = A / s; b = np.linalg.solve(A.T @ A + a * np.eye(A.shape[1]), A.T @ (Y[tr] - Y[tr].mean())); m = ok[te]; out[te[:, None] * 0 + te[:, None], np.arange(N)] = np.where(m, (np.nan_to_num(X[te]) / s) @ b + 0 * Y[tr].mean(), np.nan)
    return pd.DataFrame(out, ix, L.columns)
def run(sig, K=3, lam=1.0, minv=1e5, hedge=1.0, mult=1.0, start="2021-06-01", delay=1, exit0=True):
    S = sig.where(usd > minv).to_numpy(); c = cost.to_numpy(); r = (rt - hedge * rc).fillna(0).to_numpy(); hold = {}; out = np.zeros(T); n = 0; s0 = ix.searchsorted(pd.Timestamp(start)); log = []
    for t in range(s0, T):
        ret = sum(w * r[t, j] for j, w in hold.items()); q = S[t - delay]; cq = c[t - delay] * mult; f = {j: q[j] for j in range(N) if np.isfinite(q[j]) and np.isfinite(cq[j]) and np.isfinite(L.iat[t, j])}
        new = {j: 1 / K for j in hold if (f.get(j, 0) > 0 if exit0 else f.get(j, -9) > -cq[j])}
        for j in sorted(f, key=lambda j: -(f[j] - 2 * lam * cq[j])):
            if j in new or f[j] < 2 * lam * cq[j]: continue
            if len(new) < K: new[j] = 1 / K
            else:
                w = min(new, key=lambda k: f.get(k, -9))
                if f[j] - f.get(w, -9) > lam * 2 * (cq[j] + 0): del new[w]; new[j] = 1 / K
        for j in set(new) ^ set(hold): ret -= (c[t - delay, j] if np.isfinite(c[t - delay, j]) else .03) * mult / K; n += 1
        out[t] = ret; hold = new; log.append(len(new))
    return pd.Series(out, ix)[start:], n, np.mean(log)
if __name__ == "__main__":
    print("spread now %", (100 * spr.iloc[-1]).round(1).to_dict()); print("dollars a day, k", (usd.iloc[-1] / 1e3).round().to_dict()); f5 = fc(5); nt = 0
    for nm, s in (("ridge", f5), ("ridge10", fc(10)), ("-0.3*d20", -.3 * F["d20"]), ("-0.3*d5", -.3 * F["d5"])):
        for K in (2, 4):
            for lam in (.5, 1, 1.5):
                for mv in (1e5, 5e5):
                    x, n, hh_ = run(s, K, lam, mv); a = st(x); nt += 1
                    if mv == 1e5 or lam == 1: print(f"{nm:9} K{K} lam{lam} min ${mv/1e3:.0f}k: {a['cagr']:6.1f}% vol {a['vol']:4.0f} sr {a['sr']:5.2f} dd {a['dd']:3.0f} | 24+ {st(x['2024':])['cagr']:6.1f} {st(x['2024':])['sr']:.2f} | trades {n} held {hh_:.1f}")
    print(nt, "versions")
