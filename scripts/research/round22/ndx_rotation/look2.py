"""All facts, three horizons (5, 21, 63 sessions), three eras; rank correlation times 1000. Orientation."""
from sim import *
g = np.load(D / "feat2.npz"); L = np.cumsum(np.log1p(R), 0); rows = {}; rkp = lambda a: pd.DataFrame(a).rank(axis=1).values
for H in (5, 21, 63):
    fw = np.full((T, K), np.nan); fw[:T - H - 1] = L[H + 1:] - L[1:T - H]; st = np.arange(span(2011, 2011)[0], T - H - 1, 5); Y = rkp(np.where(M[st], fw[st], np.nan)); y0 = Y - np.nanmean(Y, 1, keepdims=True)
    for src, names in ((f, f["names"]), (g, g["names"])):
        for k in names:
            x = rkp(np.where(M[st], src[k][st], np.nan)); ok = np.isfinite(x) & np.isfinite(y0); x = np.where(ok, x, np.nan); y = np.where(ok, y0, np.nan); x -= np.nanmean(x, 1, keepdims=True); y = y - np.nanmean(y, 1, keepdims=True); ic = np.nansum(x * y, 1) / np.sqrt(np.nansum(x * x, 1) * np.nansum(y * y, 1)); d = rows.setdefault(str(k), {})
            for lab, a, b in (("a", 2011, 2015), ("b", 2016, 2020), ("c", 2021, 2026)): e = (yr[st] >= a) & (yr[st] <= b); d[f"{H}{lab}"] = 1000 * np.nanmean(ic[e])
            d[f"t{H}"] = np.nanmean(ic) / np.nanstd(ic) * (np.isfinite(ic).sum() / max(1, H / 5)) ** .5
o = pd.DataFrame(rows).T; o.to_csv(D / "look2.csv"); o["mx"] = o[["t5", "t21", "t63"]].abs().max(axis=1); o = o[o.mx > 1.7].sort_values("t21").drop(columns="mx"); print(o.round(1).to_string()); log("look2: each fact alone", 3 * len(rows), "rank correlation at 5, 21 and 63 sessions", "best t about 2.7")
