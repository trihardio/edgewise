"""Mask the open-interest and long/short facts. mask: unknown outside that day's top 100 (what the files really cover). drop: gone."""
import numpy as np, pandas as pd
A = "../alpha_miner/data/crypto/"; X = np.load(A + "X.npy", mmap_mode="r"); nm = pd.read_csv(A + "names.csv").iloc[:, 0].tolist(); rk = np.load(A + "rank.npy")
u = np.load(A + "uni.npy").astype(bool); idx = pd.DatetimeIndex(np.load(A + "idx.npy")); k = [nm.index(n) for n in ("doi", "oiq", "ls", "tta", "ttp")]
print(X.shape, nm); y = idx.year.to_numpy()
for lo, hi in ((0, 50), (50, 100), (100, 150)):
    m = u & (rk > lo) & (rk <= hi); h = np.isfinite(X[nm.index("ls")]); d = np.isfinite(X[nm.index("st")])
    print(lo, hi, "has long/short file", {int(q): round(float(h[:, y == q][m[:, y == q]].mean()), 2) for q in range(2021, 2027)}, "has spot", {int(q): round(float(d[:, y == q][m[:, y == q]].mean()), 2) for q in range(2021, 2027)})
print("December: share of the pool with a long/short value", np.isfinite(X[nm.index("ls")])[:, idx >= "2026-12-01"][u[:, idx >= "2026-12-01"]].mean())
for v in ("mask", "drop"):
    Z = np.array(X)
    for i in k: Z[i] = np.nan if v == "drop" else np.where(rk <= 100, Z[i], np.nan)
    np.save(f"lab_{v}/data/crypto/X.npy", Z)
