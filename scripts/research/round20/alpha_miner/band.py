"""Cheaper trading of the averaged book: leave a coin alone until it is more than a band away from target. band.py kind"""
from ens import *
if __name__ == "__main__": P = Panel(end="2026-12-01"); fs, M = load(kind, P); a0 = P.idx.searchsorted(pd.Timestamp("2022-01-01")) - 1; M = M / np.abs(M).sum(1)[a0:].mean()
if __name__ == "__main__": R = np.array(np.load(P.D / "ret.npy", mmap_mode="r")[:, :P.T]).T; Nt = P.net.T
def band(W, b, to="edge", k=1., lag=0, start=0):
    w = np.zeros(P.N); out = np.zeros(P.T); tn = 0
    for t in range(start, P.T - 1 - lag):
        d = W[t] - w; off = np.abs(d) > b; gone = (W[t] == 0) & (w != 0); q = np.where(off, d - np.sign(d) * b * (to == "edge"), 0); q = np.where(gone, -w, q); new = w + q; g = new @ Nt[t + 1 + lag]; c = k * np.abs(q) @ P.side; out[t + 1 + lag] = g - c; tn += np.abs(q).sum(); w = new * (1 + R[t + 1 + lag]) / (1 + g)
    return pd.Series(out, P.idx), tn / (P.T - start)
if __name__ == "__main__":
    for sp in (1, 5):
        W = slow(M, sp)
        for b in (.0005, .001, .002, .004):
            for to in ("edge", "full"): x, tu = band(W, b, to, start=a0); log(f"band {kind}", f"{kind} slow{sp} band{b} {to} turn{tu:.2f}", x)
