"""Panic baskets: on days when many large caps are oversold, buy the N most fallen; total return and return over the universe, open t+1 to close t+h, by how wide the selling is."""
from us_feat import *
Z = setup(); F = feats(Z); U = Z["big"]; C = Z["C"]; y = Z["dt"].year.to_numpy(); n = len(C); eras = [(2009, 2012), (2013, 2016), (2017, 2019), (2020, 2022), (2023, 2024), (2025, 2026)]
m20, sd = roll(C, 20, "mean"), roll(C, 20, "std"); z = np.where(U, (C - m20) / sd, np.nan); b = (z < -1.5).sum(1) / np.maximum(U.sum(1), 1); r1 = C / lag(C) - 1
f = {h: np.where(U, fwd(Z, h), np.nan) for h in (3, 5, 10)}; ew = {h: np.nanmean(v, 1) for h, v in f.items()}
def top(s, N):
    s = np.where(U & np.isfinite(s), s, -np.inf); k = np.argpartition(-s, N, 1)[:, :N]; return k
r5 = C / lag(C, 5) - 1; sel = {"fall5d": top(-r5, 20), "e5": top(-F["e5"], 20), "fall1d lowvol": top(np.where(F["rvol"] < np.log(1.5), -r1, np.nan), 20), "beta": top(F["beta"], 20), "fall5d&mom": top(np.where(F["mom"] > .2, -r5, np.nan), 20)}
print("days per era with breadth b in bucket; basket total % per trade / universe %")
for lo, hi in ((0, .1), (.1, .25), (.25, .45), (.45, .65), (.65, 1.01)):
    d = (b >= lo) & (b < hi) & (y >= 2009); print(f"b {lo}-{hi} days", [int((d & (y >= p) & (y <= q)).sum()) for p, q in eras])
    for h in (5, 10):
        print("  h", h, "univ   ", " ".join(f"{100 * np.nanmean(ew[h][d & (y >= p) & (y <= q)]):5.1f}" for p, q in eras))
        for k, s in sel.items(): v = np.nanmean(np.take_along_axis(f[h], s, 1), 1); print("  h", h, f"{k:14s}", " ".join(f"{100 * np.nanmean(v[d & (y >= p) & (y <= q)]):5.1f}" for p, q in eras))
