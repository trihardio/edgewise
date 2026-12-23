"""Short basket of the worst ranked: which facts, which target, which window, how weighted. Alpha is against SPY and IWM together. fee < 3%, $300m+, monthly."""
from lab import *
FEE = np.array(np.load(ME.parent / "us_text/data/fee3.npy", mmap_mode="r")[tt][:, J]); m0 = int(np.flatnonzero(yr[tt] >= 2014)[0]) - 1; U = band(3e8) & (FEE < .03); SD = b["sd60"][:, J]; IV = 1 / np.clip(SD, .01, .15)
def two(R):
    r = R[m0:M - 1]; A = np.c_[np.ones(len(r)), SPY[m0:M - 1], IWM[m0:M - 1]]; w, *_ = np.linalg.lstsq(A, r, rcond=None); e = r - A @ w; s = e.std(); C = np.linalg.inv(A.T @ A); a = w[0]; h = a + e; Yy = yr[np.minimum(tt[m0:M - 1] + 2, T - 1)]; return a * 1200, a / (s * C[0, 0] ** .5), w[1], w[2], a / s * 12 ** .5, s * 12 ** .5 * 100, [round(h[Yy == y].sum() * 100) for y in np.unique(Yy)]
if __name__ == "__main__":
    mc = d["mc"]; s = mc >= 3e8; vol = np.where(np.isfinite(SD[mi, ci]), SD[mi, ci], np.nan); out = {}
    for fs in ("all", "acct", "price"):
        cc = cols(d["names"], fs); XX = X[s][:, cc]
        for H in (1, 3, 6):
            y = d[f"y{H}"]
            for tk in ("ret", "vs"):
                yy = y[s] if tk == "ret" else np.clip(y[s], -.9, 3) / np.clip(vol[s], .01, .2); t = target(yy, mi[s], "ret"); p = np.full(len(mi), np.nan, "f4"); p[s] = walk(XX, t, mi[s], None, H, ridge(XX, t)); P = dense(p); out[f"{fs}_{H}_{tk}"] = p
                for wn, wt in (("ew", None), ("iv", IV)):
                    for n in (30, 100): R, to, _ = msim(P, U, n, 1, 2., sign=-1, fee=FEE, wt=wt); a, ta, b1, b2, sh, sv, ys = two(R); q = st(R, m0); print(f"{fs} H{H} {tk} {wn} {n}  {q['cagr']:.1f}% sh {sh:.2f} dd {q['dd']:.0f} alpha {a:.1f} t {ta:.1f} | resvol {sv:.0f} spy {b1:.2f} iwm {b2:.2f} | " + " ".join(map(str, ys)), flush=True)
    np.savez(D / "b3_pred.npz", **out)
