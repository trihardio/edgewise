"""Stage 3 with more ways to mix: spread-out picks and a shrunk best mix over all formulas. s5.py tag [nulls]"""
from s3 import *
def divf(g, c, e, K, phi, mx=.6):
    a = s0; m, v = g[:, a:e].mean(1), g[:, a:e].std(1) + 1e-6; s = (np.abs(m) - phi * c[:, a:e].mean(1)) / v; s[v < 2e-2] = -9; Z = np.zeros((K, e - a), np.float32); k = []
    for i in np.argsort(-s)[:3000]:
        x = g[i, a:e] - m[i]; x = x / np.linalg.norm(x) * np.sign(m[i])
        if not k or (Z[:len(k)] @ x).max() < mx: Z[len(k)] = x; k.append(i)
        if len(k) == K: break
    k = np.array(k); return k, np.sign(m[k]) / v[k] / len(k)
def ridgef(g, c, e, lam, phi):
    a = s0; X = g[:, a:e]; v = X.std(1) + 1e-6; ok = v > 2e-2; X = X / v[:, None] * ok[:, None]; mu = X.mean(1); M = X - mu[:, None]; t = e - a; mu = np.sign(mu) * np.maximum(np.abs(mu) - phi * c[:, a:e].mean(1) / v, 0); l = lam * (M**2).sum() / t
    w = (mu - M.T.dot(np.zeros(len(g))).sum() * 0 - M @ np.linalg.solve(M.T @ M / t + l * np.eye(t), M.T @ mu) / t) / l; w = w * ok; w[np.abs(w) < np.quantile(np.abs(w), .75)] = 0; r = w @ X; return np.arange(len(g)), w / v / r.std()
WAYS = {"top200 .2": lambda g, c, e: pickf(g, c, e, 200, .2), "div40 .2": lambda g, c, e: divf(g, c, e, 40, .2), "div100 .2": lambda g, c, e: divf(g, c, e, 100, .2), "div100 .5": lambda g, c, e: divf(g, c, e, 100, .5), "div300 .2": lambda g, c, e: divf(g, c, e, 300, .2), "ridge.03 .2": lambda g, c, e: ridgef(g, c, e, .03, .2), "ridge.3 .2": lambda g, c, e: ridgef(g, c, e, .3, .2)}
def coefw(P, g, c, way):
    cf = np.zeros((n, P.T), np.float32)
    for y in range(Y0, 2027): k, w = WAYS[way](g, c, yb[y]); a, b = P.idx.searchsorted(pd.Timestamp(f"{y}-01-01")) - 1, P.idx.searchsorted(pd.Timestamp(f"{y + 1}-01-01")) - 1; cf[k, a:b if y < 2026 else P.T] = w[:, None]
    return cf
if __name__ == "__main__":
    R = int(sys.argv[3]) if len(sys.argv) > 3 else 0; F = pickle.load(open(ME / f"data/s1_{tag}.pkl", "rb")); P = Panel(R=10, seed=99); keep = {}
    for w4 in (list(WAYS)[:4], list(WAYS)[4:]):
        for k, W in zip(w4, P.books(F, np.stack([coefw(P, G, C, k) for k in w4]))):
            W = scale(W, 0)
            for sp in (1, 5, 15): x, tu = P.pnl(slow(W, sp)); log("s5 " + tag, f"{k} slow{sp} turn{tu['2022':].mean():.2f}", x); keep[f"{k} {sp}"] = x
            print("   free", round(stat(P.pnl(slow(W, 5), 0)[0]["2022":])["sr"], 2))
    pd.DataFrame(keep).to_parquet(ME / f"data/s5_{tag}.parquet")
    for r in range(R): B = P.books(F, np.stack([coefw(P, N[:, r], C, k) for k in ("div100 .2", "top200 .2")])); print("shuffled", r, [round(stat(P.null_pnl(slow(scale(W, 0), 5), r)["2022":])["sr"], 2) for W in B], flush=True)
