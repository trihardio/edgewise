"""IDX: the formulas picked each January vote together on one long-only account. Hold the N best names by vote, sell when a name leaves the best N*X; buy 0.15%, sell 0.25%, one tick a side.
idxbook.py tag [nulls]"""
from s5 import *
from am import *
def picks(P, g, c, K, phi):
    cf = np.zeros((n, P.T), np.float32)
    for y in range(Y0, 2027):
        a = s0; m, v = g[:, a:yb[y]].mean(1), g[:, a:yb[y]].std(1) + 1e-6; s = (m - phi * c[:, a:yb[y]].mean(1)) / v; s[v < 2e-2] = -9; Z = np.zeros((K, yb[y] - a), np.float32); k = []
        for i in np.argsort(-s)[:4000]:
            x = g[i, a:yb[y]] - m[i]; x = x / np.linalg.norm(x)
            if not k or (Z[:len(k)] @ x).max() < .7: Z[len(k)] = x; k.append(i)
            if len(k) == K: break
        t0, t1 = P.idx.searchsorted(pd.Timestamp(f"{y}-01-01")) - 1, P.idx.searchsorted(pd.Timestamp(f"{y + 1}-01-01")) - 1; cf[np.array(k), t0:t1 if y < 2026 else P.T] = (1 / v[k] / len(k))[:, None]
    return cf
def hold(P, Z, Nn=15, X=3, gate=None, every=5, k=1., lag=0, net=None):
    """Z [T][N] votes at the close of t, traded at the open of t+1+lag. Fixed 1/Nn slots, cash earns nothing."""
    net = P.net if net is None else net; T = P.T; w = np.zeros(P.N); out = np.zeros(T); tn = np.zeros(T); t0 = P.idx.searchsorted(pd.Timestamp(f"{Y0}-01-01")) - 1
    for t in range(t0, T - 1 - lag):
        new = w.copy()
        if gate is not None and not gate[t]: new[:] = 0
        elif (t - t0) % every == 0 or (gate is not None and t and not gate[t - 1]):
            z = np.where(P.u[:, t] | (w > 0), Z[t], -np.inf); o = np.argsort(-z); rk = np.empty(P.N, int); rk[o] = np.arange(P.N); live = P.u[:, t].sum()
            keep = (w > 0) & (rk < min(Nn * X, live)); new = np.where(keep, w, 0); fr = Nn - keep.sum()
            for i in o[:Nn * X]:
                if fr <= 0 or not np.isfinite(z[i]): break
                if not keep[i] and P.u[i, t]: new[i] = 1 / Nn; fr -= 1
            if new.sum() > 1: new /= new.sum()
        d = new - w; c = k * (np.maximum(d, 0) @ P.buy[:, t] + np.maximum(-d, 0) @ P.sell[:, t]); g = new @ net[:, t + 1 + lag]; out[t + 1 + lag] = g - c; tn[t + 1 + lag] = np.abs(d).sum(); w = new * (1 + net[:, t + 1 + lag]) / (1 + g - c)
    return pd.Series(out, P.idx), pd.Series(tn, P.idx)
def ew(P): x = np.where(P.u[:, :-1], P.net[:, 1:], np.nan); return pd.Series(np.r_[0, np.nan_to_num(np.nanmean(x, 0))], P.idx)
if __name__ == "__main__":
    R = int(sys.argv[3]) if len(sys.argv) > 3 else 0; F = pickle.load(open(ME / f"data/s1_{tag}.pkl", "rb")); P = Panel("idx", end="2026-12-22", R=10, seed=99); br = np.load(P.D / "br.npy")[:P.T]; g4 = br > .4; S = f"{Y0}-01-01"
    b = ew(P); log("idx " + tag, f"{tag} pool equal weight, no cost", b, S, 245); log("idx " + tag, f"{tag} pool, breadth gate, no cost", b.where(np.r_[False, g4[:-1]], 0), S, 245)
    for (K, phi), Z in zip([(30, 1), (100, 1), (100, 2), (300, 1)], P.books(F, np.stack([picks(P, G, C, K, ph) for K, ph in [(30, 1), (100, 1), (100, 2), (300, 1)]]))):
        np.save(ME / f"data/vote_{tag}_{K}_{phi}.npy", Z.astype(np.float32))
        for Nn, X, gate in ((15, 3, None), (15, 3, g4), (30, 3, g4)): x, tu = hold(P, Z, Nn, X, gate); log("idx " + tag, f"{tag} K{K} phi{phi} N{Nn} {'breadth' if gate is not None else 'always'} turn{tu[S:].mean():.2f}", x, S, 245)
