"""Stage 3: the picks as one account. Weights of the picked formulas are added first, so opposite trades cancel, then costs are charged on what is left."""
from s2 import *
import pickle
def pickf(g, c, e, K, phi, look=None):
    a = s0 if not look else max(s0, e - look * 73); m, v = g[:, a:e].mean(1), g[:, a:e].std(1) + 1e-6; s = (np.abs(m) - phi * c[:, a:e].mean(1)) / v; s[v < 2e-2] = -9; k = np.argsort(-s)[:K]; return k, np.sign(m[k]) / v[k] / K
def coefs(P, g, c, K, phi, look=None):
    cf = np.zeros((n, P.T), np.float32); d = P.idx.year.to_numpy()
    for y in range(Y0, 2027):
        k, w = pickf(g, c, yb[y], K, phi, look); a, b = P.idx.searchsorted(pd.Timestamp(f"{y}-01-01")) - 1, P.idx.searchsorted(pd.Timestamp(f"{y + 1}-01-01")) - 1; cf[k, a:b if y < 2026 else P.T] = w[:, None]
    return cf
def scale(W, x0): g = np.abs(W).sum(1); return W / max(g[g > 0].mean(), 1e-9)     # average gross 1 over the traded years, a unit only
def slow(W, sp): return pd.DataFrame(W).ewm(span=sp, adjust=False).mean().to_numpy(np.float32) if sp > 1 else W
if __name__ == "__main__":
    F = pickle.load(open(ME / f"data/s1_{tag}.pkl", "rb")); P = Panel(R=10, seed=99, top=int(tag.split("_")[1])); cf = [(K, phi) for K in (50, 200, 1000) for phi in (0, .4, 1)]
    B = P.books(F, np.stack([coefs(P, G, C, K, ph) for K, ph in cf]))
    for (K, ph), W in zip(cf, B):
        W = scale(W, 0)
        for sp in (1, 5, 15):
            x, tu = P.pnl(slow(W, sp)); log("s3 " + tag, f"K{K} phi{ph} slow{sp} turn{tu['2022':].mean():.2f}", x)
    del B; cf = [(50, .4), (200, .4)]; res = {c: [] for c in cf}
    for r in range(8):
        B = P.books(F, np.stack([coefs(P, N[:, r], C, K, ph) for K, ph in cf]))
        for c, W in zip(cf, B): res[c].append(stat(P.null_pnl(slow(scale(W, 0), 5), r)["2022":])["sr"])
    print("shuffled, slow5", {str(k): np.round(v, 2).tolist() for k, v in res.items()})
