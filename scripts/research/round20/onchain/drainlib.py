"""Drain book machinery: sources, scores, weights, costs and the half-yearly choice (used by s27 and s28)."""
import numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
from lib import H, D, st, yr, log, ex_best
from cexlib import load, universe, clean, Px, IDX
S0, E = pd.Timestamp("2023-03-01"), pd.Timestamp("2026-11-29"); X = load(); U = universe(X); P = Px(U); nz = lambda x: x.where(x > 0); pc = P.c.shift(1); has = P.pr.notna(); ret = P.r.fillna(0).to_numpy(); prp = (P.pr - P.fu).fillna(0).to_numpy(); late = IDX > E; short_ret = np.where(late[:, None], ret, prp); live = P.live.to_numpy(); hs = (has | pd.DataFrame(np.repeat(late[:, None], len(U), 1), IDX, U)).to_numpy()
def share(sub, n): f, b = clean({e: X[e] for e in sub}, U); return (-(f.rolling(n).sum() / nz(b.rolling(n).mean()))).where(b * pc > 5e5)
SRC = {**{e: [e] for e in X}, "all": list(X)}; NS, HS = (30, 60, 90), (7, 21, 42); SIG = {(e, n): share(v, n).shift(1).to_numpy() for e, v in SRC.items() for n in NS}
for n in NS:                                                                                                                                               # average rank over the exchanges
    r = [pd.DataFrame(np.where(live, SIG[e, n], np.nan)).rank(axis=1, pct=True) for e in X]; SIG["mean rank", n] = (sum(x.fillna(.5) for x in r)).where(sum(x.notna() * 1 for x in r) >= 1).to_numpy()
def weights(s, h, perp_long=False, min_n=15):
    s = np.where(live & (hs if perp_long else True), s, np.nan); k = pd.DataFrame(s).rank(axis=1, pct=True).to_numpy(); n = np.isfinite(s).sum(1); hi = (k > 2 / 3) * 1.; lo = ((k <= 1 / 3) & hs) * 1.; hi[n < min_n] = 0; lo[n < min_n] = 0; hi /= np.maximum(hi.sum(1, keepdims=True), 1); lo /= np.maximum(lo.sum(1, keepdims=True), 1)
    return pd.DataFrame(hi).rolling(h, min_periods=1).mean().to_numpy() / 2, pd.DataFrame(lo).rolling(h, min_periods=1).mean().to_numpy() / 2
def pnl(w, m=1, perp_long=False):                                                                      # cost on the change from yesterday's drifted weights, so daily rebalancing is paid for
    a, b = w; t = lambda x: np.abs(x - np.vstack([np.zeros((1, x.shape[1])), (x * (1 + ret))[:-1]])).sum(1); return pd.Series((a * (short_ret if perp_long else ret)).sum(1) - (b * short_ret).sum(1) - m * ((.0015 if perp_long else .0020) * t(a) + .0015 * t(b)), IDX)[S0:]  # noqa: E731
def chain(W, K, m=1, perp_long=False):
    keys = list(W); R = pd.DataFrame({i: pnl(W[k], 1, perp_long) for i, k in enumerate(keys)}); a, b = np.zeros((len(IDX), len(U))), np.zeros((len(IDX), len(U))); pk = []
    for s in pd.date_range("2024-01-01", IDX[-1], freq="6MS"): p = R[R.index < s]; i = (p.mean() / p.std()).astype(float).nlargest(K).index; q = (IDX >= s) & (IDX < s + pd.DateOffset(months=6)); a[q] = sum(W[keys[j]][0][q] for j in i) / K; b[q] = sum(W[keys[j]][1][q] for j in i) / K; pk.append("/".join(map(str, keys[i[0]])))
    return pnl((a, b), m, perp_long)["2024":], pk, (a, b), R
