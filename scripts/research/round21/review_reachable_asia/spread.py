"""Is half a tick (MY) or 3/4 tick (HK) enough? Abdi-Ranaldo close/high/low spread of the names picked, checked against Singapore's quoted spread. Then sensitivity of the SG yearly choice to its first year."""
import numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore"); from eng import *; from sgload import load_sg
for m in ("sg", "my", "hk"):
    A = load_sg() if m == "sg" else load_yh(m, {"my": "2005-01-01", "hk": "2010-01-01"}[m]); Z = pd.read_pickle(D / f"{m}drift_S.pkl"); dt0 = pd.read_parquet(D / f"{m}drift_V.parquet").index; T, N = A["c"].shape
    U = Z["U"][-T:]; cost = (Z["cost"][0] + Z["cost"][1]) / 2 if m == "sg" else Z["cost"]; cost = cost[-T:]; off = len(Z["U"]) - T; H_ = np.zeros((T, N), bool)
    for d, s in Z["S"][20, "ret", 0] + Z["S"][40, "rank", 0]: H_[max(0, d + 1 - off):max(0, d + 21 - off), s[:20]] = True
    c, h, l = np.log(A["c"]), np.log(A["h"]), np.log(A["l"]); eta = (h + l) / 2; x = np.full((T, N), np.nan); x[:-1] = 4 * (c[:-1] - eta[:-1]) * (c[:-1] - eta[1:]); x[~np.isfinite(x)] = np.nan
    s2 = pd.DataFrame(x).rolling(21, min_periods=12).mean().to_numpy(); s = np.sqrt(np.maximum(s2, 0)); v = rsum(A["val"], 60) / 60; yr = A["dt"].year.to_numpy()
    for nm_, mask in (("held", H_), ("held, thin third", H_ & (v < np.nanpercentile(np.where(H_, v, np.nan), 33))), ("held since 2018", H_ & (yr[:, None] >= 2018))):
        k = mask & np.isfinite(s) & np.isfinite(c); q = ""
        if m == "sg": q = f"quoted half spread {100 * np.nanmean((((A['ask'] - A['bid']) / A['c'])[k & A['can']])) / 2:.2f}%"
        print(m, nm_, "n", int(k.sum()), f"median value a day {np.nanmedian(v[k]) / 1e3:.0f}k median price {np.nanmedian(A['raw'][k]):.2f} | estimated half spread mean {50 * np.nanmean(s[k]):.2f}% pooled {50 * np.sqrt(max(0, np.nanmean(x[k]))):.2f}% | charged a side {100 * np.nanmean(cost[k]):.2f}%", q)
V = pd.read_parquet(D / "sgdrift_V.parquet")
for tag in ("", "drift", "alivedrift", "zerodrift"):
    V = pd.read_parquet(D / f"sg{tag}_V.parquet")
    for a, y0 in ((2001, 2003), (2002, 2003), (2003, 2005), (2004, 2006), (2005, 2007), (2001, 2004)):
        C, pk = chain(V, y0, 2026, since=a); print("sg", tag or "resize", "learn from", a, "trade from", y0, stat(C), "ungated years", [y for y, p in pk.items() if "always" in p])
V = pd.read_parquet(D / "sgdrift_V.parquet"); print({y: {k: round(float(V[k][(V.index.year < y)].mean() / V[k][V.index.year < y].std() * 252**.5), 2) for k in ("20 rank gate", "20 rank always", "40 rank gate", "40 rank always")} for y in (2003, 2005, 2008)})
for m, ys in (("my", 2005), ("hk", 2010), ("sg", 2001)):
    V = pd.read_parquet(D / f"{m}drift_V.parquet"); W = V[V.index.year >= {"my": 2007, "hk": 2012, "sg": 2003}[m]]; print(m, "average of all eight", stat(W.mean(axis=1)))
