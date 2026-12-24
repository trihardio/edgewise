"""Why does the rank work and the plain fall in profit not? The rank exists only for stocks that traded Rp 1.5 bn a day when they filed. Plain forms again, by what the stock traded at the filing."""
from growth import *
v20 = np.asarray(s.a["v20"]); vt = np.array([v20[min(a, T - 1), j] for a, j in zip(t, jj)]); vt = np.nan_to_num(vt); y0 = "2020-07-01"; B = suite(None, y0, False); n = 0
gy = e.g_ytd.to_numpy("float64")
for nm, val, cut in (("profit down by half", g, -1 / 3), ("profit down by three quarters", g, -.6), ("turned to a loss", g, -.999), ("year to date down by half", gy, -1 / 3), ("year to date down by three quarters", gy, -.6)):
    for lo, hi in ((0, 5e8), (5e8, 1.5e9), (1.5e9, 5e9), (5e9, 1e14), (1.5e9, 1e14)):
        m = np.nan_to_num(state(np.where((vt >= lo) & (vt < hi), val, 9)), nan=9) < cut; print(f"{nm}, traded {lo / 1e9:.1f} to {min(hi / 1e9, 999):.1f} bn at filing: {held_test(m, y0)}"); n += 1
        if hi > 1e13 and lo < 2e9: show("  no buy + sell", diff(suite(m, y0, True), B))
# the same split by the rank among all reports of the 60 sessions before, whatever they traded
o = pd.Series(t); R_ = np.full(len(e), np.nan)
for i in range(len(e)):
    a = np.searchsorted(t, t[i] - 60); h = g[a:i + 1]; h = h[np.isfinite(h)]
    if len(h) > 30 and np.isfinite(g[i]): R_[i] = (h <= g[i]).mean()
for q in (.1, .2, .3, .4):
    for lo, lab in ((0, "all"), (1.5e9, "1.5 bn+ at filing")): m = np.nan_to_num(state(np.where(vt >= lo, R_, 9)), nan=9) <= q; print(f"rank among all filers <= {q}, {lab}: {held_test(m, y0)}"); show("  no buy + sell", diff(suite(m, y0, True), B)); n += 1
trials("growth2", n, "falling profit by liquidity at the filing")
