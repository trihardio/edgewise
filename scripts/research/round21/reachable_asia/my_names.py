import numpy as np, pandas as pd
Z = np.load("data/my_panel.npz", allow_pickle=True); dt = pd.DatetimeIndex(Z["dates"]); y = dt.year; ok = np.isfinite(Z["c"]); v = np.nan_to_num(Z["val"])
print("names trading, by year", {int(k): int(ok[y == k].any(0).sum()) for k in range(2003, 2027, 2)}); print("days", {int(k): int((y == k).sum()) for k in range(2003, 2027, 3)}); print("names a day over RM300k", {int(k): int((v[y == k].mean(0) > 3e5).sum()) for k in range(2003, 2027, 3)})
c = Z["c"]; print("flat closes %", {int(k): round(100 * float(np.nanmean(np.diff(c[y == k], axis=0)[ok[y == k][1:] & ok[y == k][:-1]] == 0))) for k in range(2003, 2027, 3)}); print("empty days (fewer than 100 names)", int((ok.sum(1) < 100).sum()))
