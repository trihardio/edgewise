"""Is fading 20-day flow in sector funds money timing, sector picking or just being long stocks?"""
from s1lib import *
SEC = groups["sector"]; mkt = r["SPX"]
def ols(y, X):
    d = pd.concat([y, X], axis=1).dropna(); A = np.c_[np.ones(len(d)), d.iloc[:, 1:]]; b = np.linalg.lstsq(A, d.iloc[:, 0].values, rcond=None)[0]; e = d.iloc[:, 0].values - A @ b; se = np.sqrt(np.diag(np.linalg.inv(A.T @ A)) * e.var()); return b, b / se
for name, c in (("sector", SEC), ("sector+index", SEC + groups["index"]), ("all stock", SEC + groups["index"] + groups["country"]), ("everything", list(F))):
    for n in (10, 20, 40, 60):
        fl = p["flow"].rolling(n).sum() / G.shift(n); S = {"raw": z(fl)}; S["demeaned"] = z(fl - fl.rolling(500, min_periods=120).mean()); x = S["demeaned"][c]; S["cross"] = x.sub(x.mean(axis=1), axis=0); x = z(fl)[c]; S["rawcross"] = x.sub(x.mean(axis=1), axis=0)
        for k, s in S.items():
            y, w = book(-s.reindex(columns=r.columns), 5, 2, c); b, t = ols(y, mkt); rv = book(-(z(r.rolling(n).sum() / vol)), 5, 2, c)[0]; b2, t2 = ols(y, pd.concat([mkt, rv], axis=1)); print(f"{name:13}{n:3} {k:9} Sharpe {sh(y[:'2016'])} {sh(y['2017':])} | mean size {w.mean(axis=1).mean()/w.abs().mean(axis=1).mean():+.2f} beta t {t[1]:.0f} alpha t {t[0]:.1f} | with reversal alpha t {t2[0]:.1f}")
