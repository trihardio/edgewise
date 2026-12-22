"""Standalone rule (numpy and pandas only) for paper wiring: target fund weights for the next US open.
Input: five daily OHLC frames with dividend-adjusted close `adj` (QQQ, SMH, SPY, TLT, GLD) and the daily T-bill return.
The check at the bottom compares it with the research weights."""
import numpy as np, pandas as pd
U = ["NDX", "SOX", "SPX", "LTB", "GLD"]; EQ = U[:3]
FUND = {"NDX": "TQQQ", "SOX": "SOXL", "SPX": "UPRO", "LTB": "TMF", "GLD": "UGL"}; LEV = pd.Series({"NDX": 3., "SOX": 3., "SPX": 3., "LTB": 3., "GLD": 2.})
LOOK = [[252], [21, 63, 126, 252], [63, 126], [126, 252]]; SETS = [U, EQ + ["GLD"], ["NDX", "LTB", "GLD"]]

def ewvol(r, span): return (r ** 2).ewm(span=span).mean() ** .5 * 252 ** .5
def bookvol(E, r, span=32):
    x, e = r.fillna(0).to_numpy(), E.to_numpy(); C = np.zeros((5, 5)); a = 2 / (span + 1); o = np.zeros(len(e))
    for i in range(len(e)): C = (1 - a) * C + a * np.outer(x[i], x[i]); o[i] = (e[i] @ C @ e[i] * 252) ** .5
    return pd.Series(o, E.index).replace(0, np.nan)
def rotation(r, cash):
    px, c = (1 + r.fillna(0)).cumprod(), (1 + cash.fillna(0)).cumprod(); ready = r.notna().rolling(260).min().fillna(0) > 0
    wk = pd.Series(r.index.to_period("W"), r.index); first = wk.ne(wk.shift(1)); tot = 0
    for L in LOOK:
        m = (sum((px / px.shift(n)).div(c / c.shift(n), axis=0) - 1 for n in L) / len(L)).where(ready, -1)
        for s in SETS:
            for k in (1, 2, 9):
                E = ((m[s].rank(axis=1, ascending=False) <= k) & (m[s] > 0)) / ewvol(r[s], 60)
                E = E.reindex(columns=U).fillna(0.).where(first, np.nan).ffill().fillna(0.); tot = tot + E.mul((.2 / bookvol(E, r)).fillna(0), axis=0)
    return tot / (len(LOOK) * len(SETS) * 3)
def dips(r, ibs):
    E = pd.DataFrame(0., r.index, U)
    for u in EQ:
        p = (1 + r[u].fillna(0)).cumprod(); d = p.diff(); g, l = d.clip(lower=0).ewm(alpha=.5).mean(), (-d).clip(lower=0).ewm(alpha=.5).mean(); rsi2 = 100 * g / (g + l); b = ibs[u]
        E[u] = (((b < .1) * 1. + (b < .2) + (b < .3)) / 6 + ((b < .2) & (rsi2 < 20)) * .5) * (.2 / ewvol(r[u], 32)).clip(upper=2)
    return E.fillna(0)
def equal_risk(E, r, cash):
    x = (E.shift(1).fillna(0) * r.sub(cash, axis=0).fillna(0)).sum(axis=1).loc["1995":]; v = (x ** 2).expanding(500).mean() ** .5 * 252 ** .5
    return E.mul((.2 / v).reindex(E.index).shift(1).ffill().fillna(0), axis=0)
def weights(r, ibs, cash, size=3., volcap=.6, step=.2):
    E = (equal_risk(rotation(r, cash), r, cash) + equal_risk(dips(r, ibs), r, cash)) / 2 * size
    E = E.mul((volcap / bookvol(E, r)).clip(upper=1).fillna(0), axis=0); E = E.div((E / LEV).sum(axis=1).clip(lower=1), axis=0); o = E.copy()
    for u in U:
        cur = 0.; v = E[u].to_numpy(); q = np.empty(len(v))
        for i, z in enumerate(v):
            if abs(z - cur) >= step or (z == 0 and cur != 0): cur = z
            q[i] = cur
        o[u] = q / LEV[u]
    return o.rename(columns=FUND)
if __name__ == "__main__":
    from ens import P, ibs, MAP, HERE, cap_book, pickle, run_open, R
    import warnings; warnings.filterwarnings("ignore")
    w = weights(P[U], pd.DataFrame({u: ibs(MAP[u][0]) for u in EQ}), P["cash"]); f = pickle.load(open(HERE / "data/fam.pkl", "rb")); w0 = cap_book((f["dm"] + f["dip"]) / 2, 3, .6)
    gap = (w - w0).abs().loc["2004":].max().max(); print("largest weight gap to the research code", gap); assert gap < 1e-6
    # statistics that need the whole return line
    a = pd.read_csv(HERE / "returns_leveraged_engine_A.csv", index_col=0, parse_dates=True).ret; c = R["cash"].reindex(a.index)
    for s, e in (("2004", None), ("2004", "2012"), ("2013", None)):
        X = P[U].sub(P["cash"], axis=0).reindex(a.index).loc[s:e].fillna(0); y = (a - c).loc[s:e]; M = np.column_stack([np.ones(len(X)), X]); b = np.linalg.lstsq(M, y, rcond=None)[0]; h = y - M @ b
        S = (M * h.to_numpy()[:, None]); V = S.T @ S
        for l in range(1, 11): G = S[l:].T @ S[:-l]; V = V + (1 - l / 11) * (G + G.T)
        B = np.linalg.inv(M.T @ M); se = np.sqrt(np.diag(B @ V @ B)); print(s, e, "alpha %/yr", round(b[0] * 25200, 1), "t", round(b[0] / se[0], 2), "betas", dict(zip(U, b[1:].round(2))))
    eq = (1 + a).cumprod(); u = eq < eq.cummax(); print("longest time under water, trading days", int(u.groupby((~u).cumsum()).sum().max()), "worst day", round(a.min() * 100, 1), a.idxmin().date())
    g = np.random.default_rng(5); q = (P["NDX"].reindex(a.index) - c).to_numpy(); z = (a - c).to_numpy(); n = len(z); d = []
    for _ in range(3000):
        i = (g.integers(0, n - 63, n // 63 + 1)[:, None] + np.arange(63)).ravel()[:n]; d.append(z[i].mean() / z[i].std() - q[i].mean() / q[i].std())
    print("Sharpe above QQQ in", round(np.mean(np.array(d) > 0) * 100, 1), "% of block bootstraps")
