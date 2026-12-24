"""Weekly hours of reward tokens: Curve-type epochs flip on Thursday 00:00 UTC, the Injective burn auction closes once a week. Mean excess over the average coin by hour of the week, halves apart."""
from cc import *
G = dict(ve=["CRV", "CVX", "BAL", "PENDLE", "AERO", "VELODROME", "FXS", "STG"], inj=["INJ"], syrup=["CAKE"], gmx=["GMX"], snx=["SNX"], jup=["JUP"], ena=["ENA"], hype=["HYPE"])
hw = (np.arange(NH) + 6 * 24) % 168  # 2019-12-01 is a Sunday; 0 = Monday 00:00
for g, L in G.items():
    X = []
    for s in L:
        if s in base: x = np.log(np.asarray(op[base[s]], float)); X.append(np.r_[np.diff(x), np.nan] - np.r_[np.diff(M), 0])
    if not X: continue
    r = np.nanmean(X, 0); r = np.clip(r, -.2, .2); out = []
    for a in range(168):
        for b in (6, 12, 24, 48):
            v = pd.Series(np.nan_to_num(r)).rolling(b).sum().shift(-b + 1).values; k = (hw == a) & np.isfinite(r); w = v[k]; h1, h2 = w[: len(w) // 2], w[len(w) // 2:]
            if len(w) > 40: out.append((min(abs(q.mean() / q.std() * len(q) ** .5) for q in (h1, h2)) * (np.sign(h1.mean()) == np.sign(h2.mean())), a, b, h1.mean() * 100, h2.mean() * 100, len(w)))
    out.sort(reverse=True); print(g, len(L), [f"dow{a//24} {a%24:02d}h +{b}h {x:+.2f}/{y:+.2f} (min|t| {t:.1f}, n {n})" for t, a, b, x, y, n in out[:3]]); q = [o for o in out if o[1] == 72]; print("   Thursday 00:", [f"+{b}h {x:+.2f}/{y:+.2f}" for t, a, b, x, y, n in sorted(q, key=lambda o: o[2])])
