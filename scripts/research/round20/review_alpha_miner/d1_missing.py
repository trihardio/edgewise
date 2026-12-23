"""Does 'this fact is missing' predict returns? For every fact: long the coins that have it, short those that do not, inside each rank bucket, before costs.
A fact whose gaps were made by a download list chosen later shows up here. Also what the corrected return files are."""
import numpy as np, pandas as pd
A = "../alpha_miner/data/crypto/"; X = np.load(A + "X.npy", mmap_mode="r"); nm = pd.read_csv(A + "names.csv").iloc[:, 0].tolist()
rk, net, u = np.load(A + "rank.npy"), np.load(A + "net.npy"), np.load(A + "uni.npy").astype(bool); idx = pd.DatetimeIndex(np.load(A + "idx.npy"))
vol = np.clip(np.nan_to_num(np.array(X[nm.index("vo")]), nan=.1), .01, None); T = len(idx)
for k in nm:
    h = np.isfinite(np.array(X[nm.index(k)])); line = []
    for lo, hi in ((0, 100), (100, 150)):
        m = u & (rk > lo) & (rk <= hi); r, n = np.zeros(T), 0
        for t in range(idx.searchsorted(pd.Timestamp("2021-12-31")), T - 1):
            a, b = m[:, t] & h[:, t], m[:, t] & ~h[:, t]
            if a.sum() > 2 and b.sum() > 2: wa, wb = 1 / vol[a, t], 1 / vol[b, t]; r[t + 1] = .5 * (wa @ net[a, t + 1]) / wa.sum() - .5 * (wb @ net[b, t + 1]) / wb.sum(); n += 1
        x = pd.Series(r, idx)["2022":"2026-11-30"]; line.append(f"{lo}-{hi}: missing {1 - h[m].mean():.2f} days {n} " + (f"sharpe {x.mean() / x.std() * 365 ** .5:.2f}" if n > 60 else "-"))
    if "missing 0.00" not in line[0] or "missing 0.00" not in line[1]: print(f"{k:5}", " | ".join(line), flush=True)
rd = lambda f: pd.read_csv(f, index_col=0).iloc[:, 0]  # noqa: E731
for f in ("returns_miner_all_corrected", "returns_miner_all_corrected_top100", "returns_miner_new_corrected"):
    for g in ("lab_drop/returns_miner_all", "lab_mask/returns_miner_all", "lab_drop/returns_miner_new", "lab_mask/returns_miner_new", "lab_base/returns_miner_all"):
        if np.allclose(rd(f + ".csv").to_numpy(), rd(g + ".csv").to_numpy()): print(f, "=", g)
