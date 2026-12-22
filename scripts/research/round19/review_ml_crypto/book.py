"""ML book from the claim's description. One slice per call: python book.py lo hi. Saves daily gross-1-per-day tranche weights' net series."""
import sys, os, time
from panel import *
t0 = time.time(); lo, hi = int(sys.argv[1]), int(sys.argv[2])
LAG = int(os.environ.get("LAG", 0))
X = np.load(D + "X.npy", mmap_mode="r"); V = pd.read_parquet(D + "V30.parquet").to_numpy()
R, FU, rk, ok = RET.to_numpy(), FUND.to_numpy(), RANK.to_numpy(), OK.to_numpy()
T, N, K = R.shape[0], R.shape[1], X.shape[0]
G = np.nan_to_num(R)                                # price return of holding from open t to open t+1
d0 = days.get_loc(pd.Timestamp("2020-09-15", tz="UTC"))
rng = np.random.default_rng(7); P = 3000
W = rng.normal(size=(K, P)).astype("float32"); ph = rng.uniform(0, 2 * np.pi, P).astype("float32")
W *= 1 / np.sqrt(K / 12)                            # rank/uniform var 1/12 a fact, so w.x has unit variance
HS = (7, 14, 28)
idx, bk = [], []                                    # members and unit-gross fact books per signal day
lin = np.zeros((3, T, K), "float32"); cur = np.zeros((3, T, P + K), "float32")
for s in range(d0 - 28, T):
    m = np.where((rk[s] >= lo) & (rk[s] <= hi) & (V[s] > 0))[0]
    if len(m) < 10: idx.append(None); bk.append(None); continue
    x = X[:, s, m]; c = np.isfinite(x)
    z = np.zeros_like(x)
    for k in range(K):
        if c[k].sum() > 5: z[k, c[k]] = pd.Series(x[k, c[k]]).rank().to_numpy() / c[k].sum() ; z[k, c[k]] -= z[k, c[k]].mean()
    z = z.astype("float32").T                       # coins x facts, centred, missing = 0
    A = np.concatenate([z, np.cos(z @ W + ph) * 0.41], 1)      # 0.41: cosine books get the same scale as rank books
    A = (A - A.mean(0)) / V[s, m][:, None]; A -= A.mean(0)
    A[:, :K][:, ~c.any(1)] = 0
    A /= len(m)
    idx.append(m); bk.append(z)
    f = np.stack([G[s + 1 + j + LAG, m] if s + 1 + j + LAG < T else np.zeros(len(m), "float32") for j in range(28)], 1)
    B = A.T @ f                                     # P+K x 28 forward days
    g = np.abs(A[:, :K]).sum(0) + 1e-9
    for h, HH in enumerate(HS):
        for j in range(HH):
            if s + 1 + j + LAG < T:
                cur[h, s + 1 + j + LAG] += B[:, j] / HH; lin[h, s + 1 + j + LAG] += B[:K, j] / g / HH
print("books", round(time.time() - t0), "s", flush=True)
qs = [q for q in pd.date_range("2021-07-01", "2026-11-30", freq="QS", tz="UTC")]
out = {}; keep = {}
for h, HH in enumerate(HS):
    th = {}
    for q in qs:
        e = days.get_loc(q)                         # book returns up to the day before the quarter starts
        Y = lin[h, d0:e]; sdv = Y.std(0) + 1e-9; U = Y / sdv; mu = U.mean(0); t = mu * np.sqrt(len(U))
        S = np.cov(U.T) ; w = {"mean": mu, "soft2": np.sign(t) * np.maximum(np.abs(t) - 2, 0)}
        for lam in (3, 10, 30): w[f"ridge{lam}"] = np.linalg.solve(S + lam * np.eye(K), mu)
        Z = cur[h, d0:e].astype("float64"); n = len(Z); M = Z @ Z.T / n; av = np.trace(M) / n
        # dual ridge on the uncentred second moment: b = Z'(ZZ'/n + lam I)^-1 1/n
        for lam in (10, 100, 1000):
            l = lam * np.trace(M) / (P + K)
            w[f"rff{lam}"] = Z.T @ np.linalg.solve(M + l * np.eye(n), np.ones(n) / n)
        th[q] = (w, sdv)
    for ver in ["mean", "soft2", "ridge3", "ridge10", "ridge30", "rff10", "rff100", "rff1000"]:
        Z_ = np.zeros((T + 40, N), "float32")        # target weights day by day, tranches overlapped
        for qi, q in enumerate(qs):
            e = days.get_loc(q); e2 = days.get_loc(qs[qi + 1]) if qi + 1 < len(qs) else T
            w, sdv = th[q]
            for s in range(e - 1, min(e2 - 1, T)):  # signal on the last day before the quarter trades on its first day
                b = s - (d0 - 28); m, z = idx[b], bk[b]
                if m is None: continue
                v = V[s, m][:, None]
                if ver.startswith("rff"):
                    A = np.concatenate([z, np.cos(z @ W + ph) * 0.41], 1); A = (A - A.mean(0)) / v; A -= A.mean(0); p = A @ w[ver] / len(m)
                else:
                    A = z / v; A -= A.mean(0); A /= np.abs(A).sum(0) + 1e-9; p = A @ (w[ver] / sdv)
                p = p - p.mean(); p /= np.abs(p).sum() + 1e-12
                p = np.clip(p, -.05, .05); p /= np.abs(p).sum() + 1e-12
                a = s + 1 + LAG; Z_[a:a + HH, m] += p / HH
        out[f"{lo}-{hi}|{HH}|{ver}"] = Z_[:T]
A = np.stack(list(out.values())).astype("float32")
np.save(f"{D}W_{lo}_{hi}{'_lag' if LAG else ''}.npy", A); print("done", A.shape, round(time.time() - t0), "s")
