"""Stock-weeks that were liquid, whose latest report is in the exchange's list but not on disk: would leaving them out use future knowledge?"""
import numpy as np, pandas as pd
import book as B
L = B.L; T, N = B.T, B.N
if __name__ == "__main__":
    e = pd.read_parquet(B.D / "events.parquet", columns=["code", "year", "per"]); l = pd.read_parquet(B.D / "list.parquet"); l = l[l.name.str.lower() == "instance.zip"].sort_values("time").drop_duplicates(["code", "year", "per"], keep="last"); J = {c[4:]: i for i, c in enumerate(L.COLS)}; l = l[l.code.isin(J)]
    l = l.merge(e.assign(have=1), how="left"); l["t"] = B.IDX.searchsorted(l.time.dt.normalize().to_numpy(), side="right") - 1; l = l[l.t < T - 1]; j = l.code.map(J).to_numpy(); H = np.full((T, N), np.nan, "float32"); H[l.t, j] = l.have.fillna(0); H = pd.DataFrame(H).ffill(limit=110).to_numpy(); v = np.nan_to_num(L.m("v20")) >= 1.5e9; C, O = np.asarray(L.m("C")), np.asarray(L.m("O")); ew = np.load(B.D / "ew.npy"); rows = []
    for t in range(int(B.IDX.searchsorted(pd.Timestamp("2021-01-04"))), T - 42, 5):
        x = C[t + 41] / O[t + 1] - ew[t + 41] / ew[t]
        for h in (0, 1): m = v[t] & (H[t] == h) & np.isfinite(x); rows.append((B.IDX[t].year, h, m.sum(), np.clip(x[m], -.6, 1.5).sum()))
        m = v[t] & ~np.isfinite(H[t]) & np.isfinite(x); rows.append((B.IDX[t].year, -1, m.sum(), np.clip(x[m], -.6, 1.5).sum()))
    d = pd.DataFrame(rows, columns="y have n s".split()).groupby(["y", "have"]).sum(); d["x40"] = (100 * d.s / d.n).round(1); print("have: 1 on disk, 0 listed but not on disk, -1 no report in 110 sessions"); print(d[["n", "x40"]].unstack())
