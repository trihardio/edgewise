"""Stage 2: each January pick formulas on earlier weeks only, trade the next year; the same on every shuffled copy. Weekly, formula P&L level (netting between formulas not credited yet)."""
from am import *
tag = sys.argv[1] if len(sys.argv) > 1 else "1_150"; ID = "idx" in tag; WY = 49 if ID else 73; Y0 = int(sys.argv[2]) if len(sys.argv) > 2 else 2010 if ID else 2022
z = np.load(ME / f"data/s1_{tag}.npz"); D = ME / "data" / ("idx" if ID else "crypto"); idx = pd.DatetimeIndex(np.load(D / "idx.npy"))[:z["G"].shape[1]]; T = len(idx); W = T // 5 + 1; wk = np.arange(T) // 5
def weekly(a): b = np.zeros((len(a), W), np.float32); np.add.at(b.T, wk, a.astype(np.float32).T); return b
G, C, N = weekly(z["G"]), weekly(z["C"]), z["N"].astype(np.float32); s0 = idx.searchsorted(pd.Timestamp("2004-01-01" if ID else "2020-10-01")) // 5; n = len(G)
yb = {y: (int(np.ceil(idx.searchsorted(pd.Timestamp(f"{y}-01-01")) / 5)) if not __import__("os").environ.get("FLOOR") else idx.searchsorted(pd.Timestamp(f"{y}-01-01")) // 5) for y in range(Y0, 2027)}; yb[2027] = W
sh = lambda x: x.mean(-1) / (x.std(-1) + 1e-9) * WY**.5  # noqa: E731
def pick(g, c, e, K, look=None, div=None, by="sr"):
    a = s0 if not look else max(s0, e - look * WY); m, v = g[:, a:e].mean(1), g[:, a:e].std(1) + 1e-6; cm = c[:, a:e].mean(1); s = ((m if ID else np.abs(m)) - cm) / v; sg = np.sign(m); s[v < 2e-2] = -9; o = np.argsort(-s)
    if div is None: k = o[:K]
    else:
        k, Z = [], []
        for i in o[:4000]:
            x = g[i, a:e] - g[i, a:e].mean(); x = x / np.linalg.norm(x) * sg[i]
            if not Z or max(np.array(Z) @ x) < div: k.append(i); Z.append(x)
            if len(k) == K: break
        k = np.array(k)
    return k, sg[k] / v[k] / len(k)
def ridge(g, c, e, lam, look=None):
    a = s0 if not look else max(s0, e - look * WY); X = g[:, a:e]; v = X.std(1) + 1e-6; X = X / v[:, None]; ok = v > 2e-2; X = X * ok[:, None]; M = X - X.mean(1, keepdims=True); mu = X.mean(1); t = e - a
    # w = (S + lam*tr)^-1 mu, by the dual; mu shrunk by its cost
    mu = np.sign(mu) * np.maximum(np.abs(mu) - c[:, a:e].mean(1) / v, 0); l = lam * (M**2).sum() / t / 100; A = M.T @ M / t; w = (mu - M @ np.linalg.solve(A + l * np.eye(t), M.T @ mu) / t) / l; w = w * ok
    r = w @ X; w = w / r.std(); return np.arange(len(g)), w / v
def chain(g, c, f):
    out = []
    for y in range(Y0, 2027): k, w = f(g, c, yb[y]); a, b = yb[y], yb[y + 1]; out.append(w @ g[k, a:b] - np.abs(w) @ c[k, a:b])
    return out
PR = {f"top{K}": (lambda g, c, e, K=K: pick(g, c, e, K)) for K in (10, 50, 200, 1000, 3000)} | {f"div{K}": (lambda g, c, e, K=K: pick(g, c, e, K, div=.6)) for K in (20, 60)} | {"top200_2y": lambda g, c, e: pick(g, c, e, 200, 2)} | {f"ridge{l}": (lambda g, c, e, l=l: ridge(g, c, e, l)) for l in (.3, 3, 30)}
if __name__ == "__main__":
    a = yb[Y0]; full = sh(G[:, a:]); print("formulas", n, "full-sample gross |sharpe| tested years: real p50/p90/max", np.percentile(np.abs(full), (50, 90, 100)).round(2)); nf = np.abs(sh(N[:, :, a:])); print("   shuffled", np.percentile(nf, (50, 90)).round(2), "max of each copy", np.sort(nf.max(0)).round(2)[[0, -1]])
    for nm, f in PR.items():
        o = chain(G, C, f); r = sh(np.concatenate(o)); g0 = sh(np.concatenate(chain(G, C * 0, f))); nn = [sh(np.concatenate(chain(N[:, j], C, f))) for j in range(N.shape[1] if "div" not in nm else 6)]
        print(f"{nm:10} real {r:5.2f} (free {g0:5.2f}) | by year", " ".join(f"{sh(x):5.2f}" for x in o), f"| {sum(sh(x) > 0 for x in o)}/{len(o)} up | shuffled mean {np.mean(nn):5.2f} max {np.max(nn):5.2f}", flush=True)
