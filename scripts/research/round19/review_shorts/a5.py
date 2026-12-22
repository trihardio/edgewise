from a3 import *
r, T = chain(); T["v"] = [M.key[k].split(":")[0] for k in T.k]; rows = []
for t in T.itertuples():
    m = M.iloc[t.k]; x = X[m.i0:m.i1]; dd = (x[:, 0] // 24).astype(int); i = np.flatnonzero(dd == t.day + E0)[0]
    n = len(t.pnl) * 24; y = x[i:i + n]; rows.append((x[i, 5], np.median(x[max(0, i - 336):i, 5]) if i else 0, y[1:, 6].sum(), (y[1:, 6] != 0).sum(), (y[:, 5] == 0).mean()))
T[["entry_qv", "med_h_qv", "fund", "nf", "zero"]] = rows
print(T.groupby("v")[["entry_qv", "med_h_qv", "fund", "nf", "zero"]].median().round(4).to_string()); print(T.groupby("v")[["fund", "zero"]].mean().round(4).to_string())
print("trades with no funding stamp at all", T[(T.nf == 0) & (T.pnl.map(len) > 1)].groupby("v").size().to_dict(), "thin entry hour under $5k", (T.entry_qv < 5e3).groupby(T.v).mean().round(3).to_dict())
T["big"] = T.entry_qv > 5e4; print(T.groupby(["v", "big"]).R.agg(["size", "mean"]).round(2).to_string())
q = T.entry_qv
for lim in (2e3, 1e4, 5e4): print("min hour volume", lim, "R", round(T[q > lim].R.mean(), 3), len(T[q > lim]))
# wick check: targets and stops hit on bars more than 25% wide
big = [(np.log(X[M.i0[t.k]:M.i1[t.k], 2] / X[M.i0[t.k]:M.i1[t.k], 3])).max() for t in T.itertuples()]; print("widest bar in coin >100% log", np.mean(np.array(big) > 1).round(3))
j = X[:, 2] / X[:, 3]; print("bars with high/low > 3:", (j > 3).sum(), "low<=0:", (X[:, 3] <= 0).sum())
