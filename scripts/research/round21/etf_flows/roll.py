"""Fade the money in leveraged funds, traded in ordinary 1x ETFs at the next open. Grid, yearly rolling choice, costs, luck checks."""
import pandas as pd, numpy as np, warnings, sys, itertools
from fam import *
warnings.filterwarnings("ignore"); p = pd.read_pickle(D / "panel.pkl"); O = pd.read_parquet(D / "real_open.parquet"); U = [u for u in F if u in O]
O = O[O.SPX.notna()][U].ffill(limit=3); IX = O.index; oo = O.shift(-2) / O.shift(-1) - 1  # row D: from the open of D+1 to the open of D+2, earned by what was known on the night of D
vol = (O / O.shift(1) - 1).rolling(60, min_periods=40).std(); P = {k: v[U].reindex(IX) for k, v in p.items()}; G = P["gross"]
SEC = [u for u in U if GROUP[u] == "sector"]; IDX = [u for u in U if GROUP[u] == "index"]; CTY = [u for u in U if GROUP[u] == "country"]; SETS = {"sector": SEC, "sector+index": SEC + IDX, "stock": SEC + IDX + CTY, "all": U}
BORROW = .005 / 252
def zz(x, n=250): return (x / x.rolling(n, min_periods=120).std()).clip(-3, 3)
def sig(kind, n):
    if kind == "flow": return zz(P["flow"].rolling(n, min_periods=max(1, n // 2)).sum() / G.shift(n))
    if kind == "ssi": return zz(P["ssi"].rolling(n, min_periods=max(1, n // 2)).sum())
    if kind == "rev": return zz(O.shift(0).pct_change(n, fill_method=None) / vol)
def weights(s, cols, mode, hold):
    x = -s[cols].where(vol[cols].notna())
    if mode == "neutral": x = x.sub(x.mean(axis=1), axis=0)
    w = x / vol[cols]
    if mode == "neutral": w = w.sub(w.mean(axis=1), axis=0)
    if mode == "long": w = (x.rank(axis=1, ascending=False) <= max(3, len(cols) // 4)).astype(float).where(x.notna())
    w = w.div(w.abs().sum(axis=1).replace(0, np.nan), axis=0).fillna(0); w = w.rolling(hold, min_periods=1).mean(); return w
def pnl(w, cost=5e-4, ret=None):
    R = oo[w.columns] if ret is None else ret; g = (w * R).sum(axis=1); t = w.diff().abs().sum(axis=1); return (g - t * cost - w.clip(upper=0).abs().sum(axis=1) * BORROW), t
def st(x):
    x = x.dropna(); e = (1 + x).cumprod(); return dict(cagr=round((e.iloc[-1] ** (252 / len(x)) - 1) * 100, 1), sharpe=round(x.mean() / x.std() * 252 ** .5, 2), dd=round((e / e.cummax() - 1).min() * 100, 1), vol=round(x.std() * 252 ** .5 * 100, 1))
def nw(x, y, L=10):  # alpha of x on y, Newey-West t
    d = pd.concat([x, y], axis=1).dropna(); X = np.c_[np.ones(len(d)), d.iloc[:, 1:].values]; Y = d.iloc[:, 0].values; b = np.linalg.solve(X.T @ X, X.T @ Y); u = X * (Y - X @ b)[:, None]; S = u.T @ u
    for l in range(1, L + 1): g = u[l:].T @ u[:-l]; S += (1 - l / (L + 1)) * (g + g.T)
    V = np.linalg.inv(X.T @ X); V = V @ S @ V; return round(b[0] * 25200, 1), round(b[0] / V[0, 0] ** .5, 1), round(b[1], 2)
if __name__ == "__main__":
    B, T = {}, {}
    for (c, cols), n, h, m, k in itertools.product(SETS.items(), (10, 20, 40, 60), (5, 20), ("net", "neutral", "long"), ("flow", "ssi")):
        w = weights(sig(k, n), cols, m, h); B[c, n, h, m, k], T[c, n, h, m, k] = pnl(w)
    B = pd.DataFrame(B); B = B.loc["2008-01":"2026-12-18"]; T = pd.DataFrame(T).loc["2008-01":]; B.to_pickle(D / "grid.pkl"); spy = oo["SPX"].loc[B.index]
    ew = {c: oo[v].mean(axis=1).loc[B.index] for c, v in SETS.items()}; rows = []
    for c in B: a, b = B[c][:"2016"], B[c]["2017":]; bench = ew[c[0]] if c[3] == "long" else spy; rows.append((*c, *[st(x)["sharpe"] for x in (a, b)], st(B[c])["cagr"], st(B[c])["dd"], *nw(B[c], bench), round(T[c].mean() * 252, 0)))
    t = pd.DataFrame(rows, columns="set n hold mode kind sh08_16 sh17_26 cagr dd alpha t beta turn_yr".split()); t.to_csv(D / "grid.csv", index=False)
    print(t.groupby(["mode", "kind", "set"])[["sh08_16", "sh17_26", "cagr", "alpha", "t", "beta", "turn_yr"]].mean().round(2).to_string()); print({c: st(v) for c, v in ew.items()}, "SPY", st(spy))
    for m in ("net", "neutral", "long"):
        q = B.xs(m, axis=1, level=3); q.columns = ["|".join(map(str, c)) for c in q.columns]; out, picks = [], []
        for y in range(2011, 2027):
            past = q[:f"{y-1}"]; s = past.mean() / past.std(); best = s.idxmax(); picks.append((y, best)); out.append(q.loc[str(y), best])
        r = pd.concat(out); av = q["2011":].mean(axis=1); print(m, "ROLL", st(r), "alpha", nw(r, ew["stock"] if m == "long" else spy), "| average of all", st(av), nw(av, ew["stock"] if m == "long" else spy), "| last picks", picks[-3:]); print("   by year", (((1 + r).groupby(r.index.year).prod() - 1) * 100).round(1).to_dict())
