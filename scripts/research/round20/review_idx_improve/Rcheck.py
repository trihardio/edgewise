"""Is the lab's R.npy the quoted price or the daily return, and what does that do to its buys?"""
import numpy as np, pandas as pd, pathlib
H = pathlib.Path(__file__).resolve().parent; A = H.parent / "idx_improve/data/np"; g = lambda n: np.load(A / f"{n}.npy", mmap_mode="r"); idx = pd.DatetimeIndex(g("idx")); cols = [str(c)[4:] for c in np.load(A / "cols.npy", allow_pickle=True)]
j = [cols.index(c) for c in ("BBRI", "TLKM", "BUMI")]; C = np.asarray(g("C")[:, j]); print("same file:", (A / "R.npy").samefile(A / "r.npy")); print(pd.DataFrame(np.hstack([g("R")[-4:, j], C[-4:] / C[-5:-1] - 1]), idx[-4:], ["R BBRI", "R TLKM", "R BUMI", "ret BBRI", "ret TLKM", "ret BUMI"]).round(4).to_string())
R = np.asarray(g("R")); U = np.asarray(g("U")) == 1; tr = np.asarray(g("tr")) == 1; O = np.asarray(g("O")); C = np.asarray(g("C")); y = idx.year.to_numpy()
k = U[:-1] & tr[1:] & (y[1:] >= 2011)[:, None]; sk = ~(R[:-1] > 0) & (R[1:] == 0); print("tradable stock-days", k.sum(), "| buy refused because the day before did not rise and the buying day itself closes unchanged: %.1f%%" % (100 * sk[k].mean()))
for h in (1, 5, 20):
    e = np.minimum(np.arange(len(C) - 1) + h, len(C) - 1); f = np.clip(C[e] / O[1:] - 1, -.9, 3); m = k & np.isfinite(f); print(f"open to close {h - 1} sessions later: refused {100 * f[m & sk].mean():.2f}%, allowed {100 * f[m & ~sk].mean():.2f}%")
