"""One fact at a time inside the Nasdaq-100: rank correlation with the next 21 sessions and the best and worst fifth against the average member, by era. Orientation only; nothing is claimed from it. -> data/look.csv"""
import numpy as np, pandas as pd
from walk import D
z = np.load(D / "ndx.npz"); f = np.load(D / "feat.npz"); M, R = z["M"], z["R"]; T, K = M.shape; days = z["days"]; yr = days.astype("datetime64[Y]").astype(int) + 1970; L = np.cumsum(np.log1p(np.clip(R, -.95, 5)), 0); H = 21
fw = np.full((T, K), np.nan); fw[:T - H - 1] = np.exp(L[H + 1:] - L[1:T - H]) - 1; step = np.arange(np.searchsorted(yr, 2011), T - H - 1, 5); out = []
def rk(a): return pd.DataFrame(a).rank(axis=1, pct=True).values
Fw = np.where(M[step], fw[step], np.nan); Fr = rk(Fw); ew = np.nanmean(Fw, 1)
for k in f["names"]:
    a = np.where(M[step], f[k][step], np.nan); r = rk(a); ok = np.isfinite(r) & np.isfinite(Fr); x, y = np.where(ok, r, np.nan), np.where(ok, Fr, np.nan); x -= np.nanmean(x, 1, keepdims=True); y -= np.nanmean(y, 1, keepdims=True)
    ic = np.nansum(x * y, 1) / np.sqrt(np.nansum(x * x, 1) * np.nansum(y * y, 1)); hi, lo = (np.nanmean(np.where(c, Fw, np.nan), 1) - ew for c in (r > .8, r <= .2)); e1 = yr[step] < 2019; s = lambda v, m: np.nanmean(v[m]); t = np.nanmean(ic) / np.nanstd(ic) * (np.isfinite(ic).sum() / 4.2) ** .5
    out.append((k, s(ic, e1), s(ic, ~e1), t, 1200 * s(hi, e1), 1200 * s(hi, ~e1), 1200 * s(lo, e1), 1200 * s(lo, ~e1)))
o = pd.DataFrame(out, columns="fact ic11_18 ic19_26 t top_a top_b bot_a bot_b".split()).set_index("fact"); o.to_csv(D / "look.csv"); print(o.round({"ic11_18": 3, "ic19_26": 3, "t": 1, "top_a": 1, "top_b": 1, "bot_a": 1, "bot_b": 1}).sort_values("t").to_string())
