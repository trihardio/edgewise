"""Big Money Lean (in the main accounts): best 20 of 486 versions each half year (live) against other numbers of versions, positions summed, coins drift and every trade back is paid. Reviewer's engine (round20/review_insider_crypto/r2_lean.py)."""
import sys, itertools, os
from common import *
sys.path.insert(0, str(RES / "round20/review_insider_crypto")); import r2_lean as r2
r, f, can = r2.returns(); days = r2.days; s0, s1 = int(np.searchsorted(days, pd.Timestamp("2023-11-01"))), len(days) - 1; ix = days + pd.Timedelta(days=1)
fb, fg = r2.facts("B", r2.M), r2.facts("G", r2.M); comb = {k: r2.rk(fb[k] + fg[k]) for k in fb}; vers = list(itertools.product(comb, (.1, .2, .3), (0, .1, .2), (1, 3, 7)))
WW = {v: r2.book(comb[v[0]], can, v[1], v[2], v[3], s0).astype("float32") for v in vers}; res = {}
for v, W in WW.items():
    g, d = r2.pnl(W, r, f, 0); res[(1, v)] = g - d * .0015; res[(-1, v)] = r2.pnl(-W, r, f, .0015)[0]
R = pd.DataFrame(res, ix).iloc[s0:s1]; R.columns = range(R.shape[1]); KEY = list(res); print("versions", len(KEY), "days", ix[s0].date(), ix[s1 - 1].date(), flush=True)
def account(W, cost, band=.001):
    h, out = np.zeros(W.shape[1]), np.zeros(len(W))
    for t in range(len(W)):
        d = W[t] - h; d = np.where((np.abs(d) > band) | (W[t] == 0), d, 0); n = h + d; g = (n * r[t]).sum() - (n * f[t]).sum() - np.abs(d).sum() * cost; out[t] = g; h = n * (1 + r[t]) / (1 + g)
    return pd.Series(out, ix).iloc[s0:s1]["2024-07-01":]
pts = [t for t in pd.date_range("2024-07-01", ix[s1], freq="MS") if t.month in (1, 7)]
def chained(k):
    W = np.zeros(r.shape)
    for a, b in zip(pts, pts[1:] + [ix[s1] + pd.Timedelta(days=9)]):
        p = R[R.index < a - pd.Timedelta(days=1)]; m = (ix >= a) & (ix < b); top = (p.mean() / p.std()).nlargest(k).index if k else [i for i, q in enumerate(KEY) if q[0] == 1]
        for c in top: W[m] += KEY[c][0] * WW[KEY[c][1]][m] / len(top)
    return W
out = {}
for k in (20, 1, 5, 10, 40, 80, 160, 0):
    W = chained(k); a, b = account(W, .0015), account(W, .003); out[k] = a; n = k or 243; go("big_money_lean", f"best {k} each half year" + (" (live)" if k == 20 else "") if k else "all 243 follow versions", n, a, b)
    if k != 20: print("   minus live, t:", *map(float, diff_t(a, out[20])), "at equal swings", *map(float, diff_t(a * float(out[20].std() / a.std()), out[20])), flush=True)
for y in pts: p, n = R[R.index < y], R[(R.index >= y) & (R.index < y + pd.DateOffset(months=6))]; s = p.mean() / p.std(); q = n.mean() / n.std(); z = [i for i, u in enumerate(KEY) if u[0] == 1]; print(y.date(), "rank correlation past to next half year, follow versions %.2f" % s[z].rank().corr(q[z].rank()), "live 20: next Sharpe %.1f, middle version %.1f" % (q[s.nlargest(20).index].mean() * 19.1, q[z].median() * 19.1))
save("lean_live", out[20]); save("lean_all", out[0]); save("lean_80", out[80])
