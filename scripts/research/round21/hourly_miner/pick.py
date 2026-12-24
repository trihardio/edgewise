"""pick.py kind seed null lo hi: one bag = formulas lo..hi. For each year 2021-26 the picks come from earlier years only: (|gross| - lam x cost) / swing on weekly sums, spread out (weekly correlation under 0.6), 40/100/300 of them,
weight = sign / own swing. Saves the summed target of each lam, [lam][hours][coins] float16, as data/m_<kind>_<seed>_<null>_<lo>/<year>.npy"""
from hm import *
LAMS = (.2, .5, 1.)
def load(kind, seed, null, lo, hi, ys=YEARS):
    d = D / f"s_{kind}_{seed}_{null}"; F = pickle.load(open(d / "F.pkl", "rb"))[lo:hi]; Z = {y: np.load(d / f"{y}.npz") for y in ys}
    G = pd.DataFrame(np.concatenate([Z[y]["G"][lo:hi] for y in ys], 1).T, pd.DatetimeIndex(np.concatenate([Z[y]["days"] for y in ys]))); C = pd.DataFrame(np.concatenate([Z[y]["C"][lo:hi] for y in ys], 1).T, G.index); return F, G.resample("W").sum(), C.resample("W").sum()
def choose(G, C, before, lam, Ks=(40, 100, 300), cap=.6):
    g, c = G[G.index < before].to_numpy(np.float64), C[C.index < before].to_numpy(np.float64); sd = g.std(0) + 1e-9; m = g.mean(0); s = (np.abs(m) - lam * c.mean(0)) / sd; s[(np.abs(g) > 0).mean(0) < .3] = -9; o = np.argsort(-s)
    z = (g - m) / sd / np.sqrt(len(g)); sel, out = [], []
    for i in o:
        if s[i] <= 0 or len(sel) >= max(Ks): break
        if not sel or np.abs(z[:, i] @ z[:, sel]).max() < cap: sel.append(i)
    for K in Ks: w = np.zeros(g.shape[1]); k = np.array(sel[:K], int); w[k] = np.sign(m[k]) / sd[k]; out.append(w / max(np.abs(w).sum(), 1e-12))
    return np.mean(out, 0), sel
if __name__ == "__main__":
    kind = sys.argv[1]; seed, null, lo, hi = map(int, sys.argv[2:6]); F, G, C = load(kind, seed, null, lo, hi); out = D / f"m_{kind}_{seed}_{null}_{lo}"; out.mkdir(exist_ok=True)
    for Y in range(2021, 2027):
        co = [choose(G, C, pd.Timestamp(f"{Y}-01-01"), l)[0] for l in LAMS]; A = Chunk(Y, null=null and null * 100 + Y, dec=True).books(F, np.stack(co)); A /= np.abs(A).sum(2).mean(1)[:, None, None] + 1e-12; np.save(out / f"{Y}.npy", (A * 100).astype(np.float16))
        gy, cy = G[G.index.year == Y], C[C.index.year == Y]; print(kind, seed, null, lo, Y, "next-year gross per 1.00 cost of picks:", " ".join(f"lam{l}: {(gy @ w).sum() / (cy @ np.abs(w)).sum():.2f}" for l, w in zip(LAMS, co)), flush=True)
