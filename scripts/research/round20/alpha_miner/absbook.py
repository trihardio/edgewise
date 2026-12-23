"""IDX formulas that may hold cash. Each January the K formulas with the best Sharpe after costs on earlier weeks get one equal vote; the account holds the average of their holdings.
absbook.py tag[,tag] [nulls]: long-only, no leverage; a stock under 1% of the votes is not held, an order is placed when a holding is over 1% of equity off target."""
import sys; TAGS = sys.argv[1].split(","); NR = int(sys.argv[2]) if len(sys.argv) > 2 else 0; sys.argv = [sys.argv[0], TAGS[0]]
from s2 import *
import pickle
def load_(t): z = np.load(ME / f"data/s1_{t}.npz"); return weekly(z["G"]), weekly(z["C"]), z["N"].astype(np.float32), pickle.load(open(ME / f"data/s1_{t}.pkl", "rb"))
def best(g, c, e, K, mx=.95):
    x = g[:, s0:e] - c[:, s0:e]; v = x.std(1) + 1e-6; s = x.mean(1) / v; s[v < .1] = -9; Z = np.zeros((K, e - s0), np.float32); k = []
    for i in np.argsort(-s)[:5000]:
        q = x[i] - x[i].mean(); q /= np.linalg.norm(q)
        if not k or (Z[:len(k)] @ q).max() < mx: Z[len(k)] = q; k.append(i)
        if len(k) == K: break
    return np.array(k)
def coef(P, g, c, K):
    cf = np.zeros((len(g), P.T), np.float32)
    for y in range(Y0, 2027): t0, t1 = P.idx.searchsorted(pd.Timestamp(f"{y}-01-01")) - 1, P.idx.searchsorted(pd.Timestamp(f"{y + 1}-01-01")) - 1; cf[best(g, c, yb[y], K), t0:t1 if y < 2026 else P.T] = 1 / K
    return cf
def trade(P, W, k=1., lag=0, b=.01, fl=.01, x=1., cash=0.):
    W = np.where(W < fl, 0, W) * x; W = W / np.maximum(W.sum(1), 1)[:, None]; w = np.zeros(P.N); out = np.zeros(P.T); tn = np.zeros(P.T); ex = np.zeros(P.T); a = P.idx.searchsorted(pd.Timestamp(f"{Y0}-01-01")) - 1
    for t in range(a, P.T - 1 - lag):
        d = W[t] - w; d = np.where((np.abs(d) > b) | (W[t] == 0), d, 0); d = np.where((d > 0) & ~P.u[:, t], 0, d); new = w + d; over = new.sum()
        if over > 1: new = w + np.where(d > 0, d * max(0, 1 - (w + np.minimum(d, 0)).sum()) / max(d[d > 0].sum(), 1e-9), d)
        d = new - w; c = k * (np.maximum(d, 0) @ P.buy[:, t] + np.maximum(-d, 0) @ P.sell[:, t]); nt = P.net[:, t + 1 + lag]; g = new @ nt + cash * (1 - new.sum()) / 245; j = t + 1 + lag; out[j] = g - c; tn[j] = np.abs(d).sum(); ex[j] = new.sum(); w = new * (1 + nt) / (1 + g - c)
    return pd.Series(out, P.idx), pd.Series(tn, P.idx), pd.Series(ex, P.idx)
def swap(P, W, r):
    Q = np.zeros_like(W); bl = np.arange(P.T) // 91
    for t in range(P.T): j = np.nonzero(W[t])[0]; pm = P.perm[r, bl[t], j]; ok = pm >= 0; Q[t, pm[ok]] = W[t, j[ok]]
    return Q
if __name__ == "__main__":
    S = f"{Y0}-01-01"; P = Panel("idx", end="2026-12-22", R=10, seed=99); Ks = (30, 100, 300); tot = 0
    for t in TAGS:
        g, c, nn, F = load_(t); e = yb[2026]; q = [best(g, c, yb[y], 100) for y in range(Y0, 2027)]; print(t, "best 100, sharpe after costs before", np.mean([sh((g - c)[k, s0:yb[y]]).mean() for k, y in zip(q, range(Y0, 2027))]).round(2), "next year", np.mean([sh((g - c)[k, yb[y]:yb[y + 1]]).mean() for k, y in zip(q, range(Y0, 2027))]).round(2), "all formulas next year", np.mean([np.median(sh((g - c)[:, yb[y]:yb[y + 1]])) for y in range(Y0, 2027)]).round(2))
        B = P.books(F, np.stack([coef(P, g, c, K) for K in Ks]))
        for K, W in zip(Ks, B): x, tu, ex = trade(P, W); log("abs", f"{t} K{K} in{ex[S:].mean():.2f} turn{tu[S:].mean():.3f}", x, S, 245)
        tot = tot + B.mean(0) / len(TAGS)
        for r in range(NR): B = P.books(F, np.stack([coef(P, nn[:, r], c, K) for K in (100,)])); x = trade(P, swap(P, B[0], r))[0]; log("abs null", f"{t} K100 shuffled search {r}", x, S, 245)
    np.save(ME / f"data/abs_{'_'.join(TAGS)}.npy", tot.astype(np.float32)); x, tu, ex = trade(P, tot); log("abs", f"mean of all, in{ex[S:].mean():.2f} turn{tu[S:].mean():.3f}", x, S, 245)
    for nm, a in (("x1.5", dict(x=1.5)), ("x2", dict(x=2.)), ("2x cost", dict(k=2)), ("one day late", dict(lag=1)), ("cash earns 4%", dict(cash=.04))): log("abs", f"mean of all {nm}", trade(P, tot, **a)[0], S, 245)
    z = [stat(trade(P, swap(P, tot, r))[0][S:], 245) for r in range(6)]; print("same exposure, random stocks: cagr", np.round([a["cagr"] for a in z], 1), "dd", np.round([a["dd"] for a in z]))
