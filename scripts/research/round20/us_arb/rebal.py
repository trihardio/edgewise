"""The slot book let its ten slots drift apart for 20 years (one fund reached 33% of the money in December 2026). Same family with the slots made equal again on the first session of every quarter, at the funds' own spreads. args: cost multiple, extra delay -> data/famq_<tag>.pkl"""
import sys; from tilt import *; import chain
def bookq(S, R, C, K, lam, s0, delay=1, mult=1.0):
    T, N = S.shape; hold = np.full(K, -1); val = np.full(K, 1.0 / K); out = np.zeros(T); W = np.zeros((T, N), "f4"); cd = np.zeros(T); q = ix.quarter.to_numpy()
    for t in range(s0, T):
        v0 = val.sum(); m = hold >= 0; val[m] *= 1 + R[t, hold[m]]
        row, cq = S[t - delay], C[t - delay]; f = np.where(np.isfinite(row) & np.isfinite(cq), row, -np.inf); f2 = f.copy(); f2[hold[hold >= 0]] = -np.inf; cand = [j for j in np.argsort(-f2)[:K] if f2[j] > -np.inf]
        for k in sorted(range(K), key=lambda k: f[hold[k]] if hold[k] >= 0 else -np.inf):
            if not cand: break
            h, j = hold[k], cand[0]; ch = 0.0 if h < 0 else (cq[h] if np.isfinite(cq[h]) else .01)
            if h < 0 or f[h] == -np.inf or f[j] - f[h] > lam * (ch + cq[j]): c = (ch + cq[j]) * mult; cd[t] += val[k] * c / v0; val[k] *= 1 - c; hold[k] = j; cand.pop(0)
        if q[t] != q[t - 1]:
            g = val.mean(); c = np.array([cq[h] if h >= 0 and np.isfinite(cq[h]) else (.01 if h >= 0 else 0.) for h in hold]) * mult; fee = (np.abs(val - g) * c).sum(); cd[t] += fee / v0; val[:] = (val.sum() - fee) / K
        out[t] = val.sum() / v0 - 1; m = hold >= 0; np.add.at(W[t], hold[m], val[m] / val.sum())
    return out, W, cd
if __name__ == "__main__":
    mult, dl = float(sys.argv[1]), 1 + int(sys.argv[2]); chain.book = bookq; K_ = {}; A = chain.family(mult, dl, hed=("0",), keepW=K_ if mult == 1 and dl == 1 else None); A.astype("f4").to_pickle(D / f"famq_c{mult:g}_d{dl}.pkl"); s, pk = chain.chain(A[[c for c in A if c[5] > 0]]); show(f"equal slots, cost x{mult:g}, delay {dl}", s); print("  ", yrs(s))
    if mult == 1 and dl == 1: s[:"2026-12-22"].rename("ret").rename_axis("date").to_csv(H / "returns_snapback_shield.csv")
    if K_:
        w = K_[("ens", 10, .01, "mean")][1]; print("largest single fund: median %.0f%%, most %.0f%%" % (100 * np.median(w[s0 + 5:].max(1)), 100 * w[s0 + 5:].max())); _, w0, _ = book(ens - np.nan_to_num(Bf - 1) * (gm.to_numpy()[:, None] * .01), R, p["C"].astype("f8"), 10, 2, s0); print("  before: median %.0f%%, most %.0f%%" % (100 * np.median(w0[s0 + 5:].max(1)), 100 * w0[s0 + 5:].max())); i = np.flatnonzero(w[-1] > 0); print({p["syms"][k]: round(100 * float(w[-1][k]), 1) for k in i})
