from book import *
t = pd.read_parquet(HH / "lab_tr2.parquet"); a = Y0[2015]
pr = np.isfinite(P[t.k.values, t.i.values]); s = t.src == 0; print("SEC-priced trades", s.sum(), "no printed price on the fill day", (s & ~pr).sum(), "net of those", t[s & ~pr].net.sum().round(3), "| with a print", t[s & pr].net.sum().round(3), "| yahoo", t[~s].net.sum().round(3))
# gain booked on the first print after an unprinted fill = move that began before the fill
g = 0; n = 0
for i, k, d, w in t[s & ~pr][["i", "k", "days", "w"]].values:
    i, k, d = int(i), int(k), int(d); f = np.flatnonzero(np.isfinite(P[k:k + d, i]))
    if len(f): g += -w * R0[k + f[0], i]; n += 1
print("first-print gain", round(g, 4), n)
print("falls over 25% in a day:"); print(t[t.fall < -.25].sort_values("net", ascending=False)[["n", "dt", "src", "at", "fall", "w", "net"]].head(43).assign(d=lambda x: days[np.minimum(x.dt.map(lambda v: np.searchsorted(days, np.datetime64(v, 'D'))).values + x["at"].values, T - 1)]).drop(columns="dt").round(3).to_string(index=False, header=False))
L = np.load(HH / "lab_main.npz"); r = np.zeros(T); r[L["t"]] = L["ret"]; c = pd.read_csv(Path(__file__).parents[1] / "us_text/returns_paper_sellers.csv").ret.values; ix = np.arange(T - len(c), T) if len(c) != T - a else np.arange(a, T)
SP, _ = etf("SPY"); X = np.c_[np.ones(len(ix)), IW[ix], SP[ix]]
def reg(y, X):
    b, *_ = np.linalg.lstsq(X, y, rcond=None); e = y - X @ b; V = np.linalg.inv(X.T @ X) * e.var(); return b, b / np.sqrt(np.diag(V))
for nm, y in (("lab chain", c), ):
    for q, XX in (("IWM", X[:, :2]), ("SPY", X[:, [0, 2]]), ("both", X)): b, tt = reg(y, XX); print(nm, q, "alpha %/y", round(b[0] * 25200, 2), "t", round(tt[0], 2), "beta", b[1:].round(3), "t", tt[1:].round(1))
