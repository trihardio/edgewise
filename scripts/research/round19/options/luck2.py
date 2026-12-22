"""Luck checks of the final capped book: signal shifted in time, always-on, flipped, beta, leverage and ruin odds, month blocks."""
from final import *
import json
ix = SG["BTC"].index; FR = np.where((ix.dayofweek == 4) & (ix >= "2019-07-01"))[0]; KEY = [("lo", *k) for k in LO] + [("hi", *k) for k in CAP_]
M = {(c, k): np.array([series(c, [i], k[2], STR[k[1]], False, "T")[0].to_numpy(np.float32) for i in FR]) for c in ("BTC", "ETH") for k in KEY}
W = {c: P(SG[c]).to_numpy()[FR] for c in SG}
def fam_w(W, mode=None):
    X = {}
    for k in KEY:
        r = 0
        for c in W:
            p = W[c]; w = np.clip(2 * (.75 - p), 0, 1) if k[0] == "lo" else np.clip(2 * (p - .25), 0, 1)
            if mode == "flip": w = 1 - w
            if mode == "on": w = np.full(len(p), .5)
            r = r + .5 * np.nan_to_num(w).astype(np.float32) @ M[c, k]
        X[k] = r
    return pd.DataFrame(X, index=ix).set_axis(KEY, axis=1)["2019-07":"2026-12-21"]
def roll(X, how):
    o = []; L = KEY[:7]; Hh = KEY[7:]
    for y in range(2021, 2027):
        s = X.loc[:str(y - 1)]; s = s.mean() / (s.std() + 1e-9); n = X.loc[str(y)]
        o.append(n[s[L].idxmax()] + n[s[Hh].idxmax()] * (s[Hh].max() > 0) if how == "pick" else n[[k for k in L if s[k] > 0] or L].mean(axis=1) + (n[[k for k in Hh if s[k] > 0]].mean(axis=1) if (s[Hh] > 0).any() else 0))
    return pd.concat(o)
X = fam_w(W); R = {h: roll(X, h) for h in ("pick", "avg")}
for h in R: show(f"FINAL {h}", R[h], log=False)
s = X.mean() / X.std(); print("2027 pick", s[KEY[:7]].idxmax(), s[KEY[7:]].idxmax())
for m in ("on", "flip"): show(f"control {m} avg", roll(fam_w(W, m), "avg"), log=False)
rng = np.random.default_rng(3); B = []
for _ in range(400):
    k = int(rng.integers(8, len(FR) - 8)); Y = fam_w({c: np.roll(np.nan_to_num(W[c], nan=.5), k) for c in W}); B.append([st(roll(Y, h))[m] for h in ("pick", "avg") for m in ("cagr", "sh")])
B = np.array(B)
for j, h in ((0, "pick"), (2, "avg")): print("shifted signal", h, "cagr 5/50/95", np.percentile(B[:, j], [5, 50, 95]).round(1), "beats real: cagr", (B[:, j] >= st(R[h])["cagr"]).mean().round(3), "sharpe", (B[:, j + 1] >= st(R[h])["sh"]).mean().round(3))
hold = .5 * sum(pd.Series(np.r_[0, coin(c).S[1:] / coin(c).S[:-1] - 1], coin(c).ix) for c in ("BTC", "ETH"))
for h, e in R.items():
    x = hold.loc[e.index]; b = np.cov(e, x)[0, 1] / x.var(); a = e - b * x; mo = (1 + e).resample("ME").prod() - 1; wk = e.resample("28D").sum(); k = e.std() / x.std(); yy = (1 + e).groupby(e.index.year).prod()
    print(h, "beta", round(b, 2), "alpha/yr", round(a.mean() * 36500, 1), "t(28d blocks)", round(wk.mean() / wk.std() * len(wk) ** .5, 2), "| w/o best yr", st(e[e.index.year != yy.idxmax()]), "| w/o best 3 months", round(((1 + mo.sort_values()[:-3]).prod() ** (12 / (len(mo) - 3)) - 1) * 100, 1), "| hold same vol", st(x * k)["cagr"], st(x * k)["dd"], "| months up", round((mo > 0).mean(), 2), "dec26", round(((1 + e["2026-12"]).prod() - 1) * 100, 1))
    v = e.to_numpy(); n = 365 * 5
    for L in (1, 2, 3, 4):
        z = np.array([np.concatenate([v[s:s + 28] for s in rng.integers(0, len(v) - 28, n // 28)]) for _ in range(2000)]) * L; q = np.cumprod(1 + z, 1); d = (q / np.maximum.accumulate(q, 1)).min(1)
        print("   lev", L, st(e * L), "P(50% drawdown in 5y)", (d < .5).mean().round(3), "P(ends below start)", (q[:, -1] < 1).mean().round(3), "median 5y CAGR", round((np.median(q[:, -1]) ** .2 - 1) * 100, 1))
    out = pd.DataFrame({"date": e.index.date, "ret": e.round(8)}); out.to_csv(H / f"returns_vol_regime_{h}.csv", index=False)
