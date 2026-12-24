"""Is a stored value of day D from the end of D in every year? The crowd's long/short ratio falls when the price rises within the day, so its change must follow the return of D (00:00 to 00:00 UTC).
A change that follows D + 1 would be future data; D - 1 would be a day old. Median over coins of the daily rank correlation across coins, by half year and venue."""
from p3lib import *
import re
R20 = H.parents[1] / "round20"; days = rl.days; P = pd.DataFrame(rl.O).ffill().to_numpy(); i0 = pd.Series(range(len(rl.grid)), rl.grid)
a = P[np.nan_to_num(i0.reindex(days).to_numpy(), nan=0).astype(int)]; ret = np.vstack([a[1:] / a[:-1] - 1, np.full((1, a.shape[1]), np.nan)])     # ret[t] = return of day t
X = {k: {} for k in ("ttp", "tta", "ls")}
for c in rl.C:
    s = re.sub(r"^1(?:000)+", "", c[:-4]); p = next((q for q in (R20 / f"insider_crypto/data/okx/{s}.parquet", H / f"data/okx/{s}.parquet") if q.exists()), None)
    if p is None: continue
    x = pd.read_parquet(p).drop_duplicates(["col", "t"]).pivot(index="t", columns="col", values="v")
    for k in X:
        if k in x: X[k][c] = x[k].reindex(days)
V = {f"{e}_{k}": rl.Z[f"{e}_{k}"].astype(float) for e in "BG" for k in X} | {f"X_{k}": pd.DataFrame(v).reindex(index=days, columns=rl.C).to_numpy(float) for k, v in X.items()}
half = days.year.astype(str) + np.where(days.month <= 6, "a", "b")


def corr(u, v):
    u, v = np.where(np.isfinite(u) & np.isfinite(v) & rl.M, u, np.nan), np.where(np.isfinite(u) & np.isfinite(v) & rl.M, v, np.nan); a, b = rl.rk(u), rl.rk(v); a, b = a - np.nanmean(a, 1, keepdims=True), b - np.nanmean(b, 1, keepdims=True)
    return np.where(np.isfinite(u).sum(1) >= 15, np.nansum(a * b, 1) / np.sqrt(np.nansum(a * a, 1) * np.nansum(b * b, 1)), np.nan)


np.seterr(all="ignore")
import warnings; warnings.simplefilter("ignore")
for n in ("B_ls", "G_ls", "X_ls", "B_ttp", "G_ttp", "X_ttp", "X_tta", "G_tta"):
    v = np.where(V[n] > 0, V[n], np.nan); d = np.vstack([np.full((1, v.shape[1]), np.nan), np.log(v[1:] / v[:-1])]); T = {}
    for k in (-1, 0, 1): r = np.roll(ret, -k, 0); T[f"D{k:+d}"] = pd.Series(corr(d, r)).groupby(half).mean()
    print(n, "change of day D against the return of\n", pd.DataFrame(T).T.round(2).to_string())
for k in ("ls", "ttp"):                                                                  # OKX against Gate directly
    f = lambda e: (lambda v: np.vstack([np.full((1, v.shape[1]), np.nan), np.log(v[1:] / v[:-1])]))(np.where(V[f"{e}_{k}"] > 0, V[f"{e}_{k}"], np.nan)); g, x = f("G"), f("X")
    print("OKX", k, "stamped D + j against Gate of D\n", pd.DataFrame({j: pd.Series(corr(g, np.roll(x, -j, 0))).groupby(half).mean() for j in (-1, 0, 1)}).T.round(2).to_string())
f = lambda v: np.vstack([np.full((1, v.shape[1]), np.nan), np.log(np.where(v[1:] > 0, v[1:], np.nan) / np.where(v[:-1] > 0, v[:-1], np.nan))]); d = f(V["X_ls"]); a, b = (pd.Series(corr(d, np.roll(ret, k, 0)), days)["2026-05-15":].rolling(5).mean() for k in (0, 1))
w = pd.DataFrame({"with D": a, "with D-1": b}); s = (w["with D"] < w["with D-1"]); print("\nOKX: first day from which its change goes with the return of D for good:", s[~s].index[-1].date()); print(w[::12].round(2).T.to_string())
sw = []                                                                                  # coin by coin: the day the stamp changes, by the largest gain in fit of a change at that day
for j in range(d.shape[1]):
    i = np.flatnonzero(days >= pd.Timestamp("2026-05-15")); x = d[i, j]; g0, g1 = x * ret[i, j], x * ret[i - 1, j]
    if np.isfinite(g0).sum() < 150: continue
    z = np.nancumsum(g1 - g0); k = int(np.argmin(z)); sw.append(str(days[i[k]].date()))
print("coins", len(sw), "switch day, most common:", pd.Series(sw).value_counts().head(8).to_dict())
