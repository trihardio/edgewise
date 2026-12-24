"""Coins tied to a world event with a public date: CHZ and football tournaments, AI coins and Nvidia (results 21:20 UTC, GTC keynote). Excess over BTC and ETH, before costs. Dates typed in from public calendars."""
from cc import *
def ex(syms, t, a, b):
    h = int(np.ceil(hour(t))); v = []
    for s in syms:
        if s not in base: continue
        o, f = arr(base[s]); 
        if h + max(a, b) >= NH or h + a < 0 or not (np.isfinite(o[h + a]) and np.isfinite(o[h + b])): continue
        v.append(o[h + b] / o[h + a] - 1 - .5 * (arr(BT)[0][h + b] / arr(BT)[0][h + a] - 1) - .5 * (arr(ET)[0][h + b] / arr(ET)[0][h + a] - 1))
    return np.mean(v) if v else np.nan
def tab(nm, syms, L):
    print(nm); R = []
    for t in L: R.append([ex(syms, t, -336, 0), ex(syms, t, -72, 0), ex(syms, t, 0, 24), ex(syms, t, 0, 72), ex(syms, t, 0, 168), ex(syms, t, 0, 336)])
    R = np.array(R); n = np.isfinite(R).sum(0); print("  -14d -3d | +1d +3d +7d +14d mean%", (100 * np.nanmean(R, 0)).round(1), "t", (np.nanmean(R, 0) / np.nanstd(R, 0, ddof=1) * n ** .5).round(1), "n", n, "share down", (np.nansum(R < 0, 0) / n).round(2)); print("  +7d each", (100 * R[:, 4]).round(1).tolist())
big = ["2021-06-11 19:00", "2022-11-20 16:00", "2024-06-14 19:00", "2025-06-15 00:00", "2026-06-11 19:00"]; oth = ["2022-01-09 16:00", "2024-01-12 16:00", "2024-06-21 00:00", "2025-12-21 19:00", "2022-07-06 19:00", "2025-07-02 16:00", "2023-07-20 07:00"]; ucl = ["2021-09-14 16:45", "2022-09-06 16:45", "2023-09-19 16:45", "2024-09-17 16:45", "2025-09-16 16:45", "2026-09-08 16:45"]; fin = ["2021-05-29 19:00", "2022-05-28 19:00", "2023-06-10 19:00", "2024-06-01 19:00", "2025-05-31 19:00", "2026-05-30 16:00"]
for n, L in (("CHZ, men's Euro, World Cup, Club World Cup open", big), ("CHZ, other tournaments open", oth), ("CHZ, Champions League season opens", ucl), ("CHZ, Champions League final", fin)): tab(n, ["CHZ"], L)
rng = np.random.default_rng(0); z = np.array([ex(["CHZ"], T0 + pd.Timedelta(hours=int(h)), 0, 168) for h in rng.integers(11000, NH - 400, 3000)]); print("CHZ random 7 days", round(100 * np.nanmean(z), 2), "sd", round(100 * np.nanstd(z), 1), "chance that 5 draws average this low", np.mean(rng.choice(z[np.isfinite(z)], (20000, 5)).mean(1) <= np.nanmean([ex(["CHZ"], t, 0, 168) for t in big])))
AI = ["FET", "AGIX", "OCEAN", "RNDR", "RENDER", "GRT", "TAO", "NEAR", "WLD", "AKT", "ARKM", "IO", "VIRTUAL"]
nv = [d + " 21:20" for d in "2021-02-24 2021-05-26 2021-08-18 2021-11-17 2022-02-16 2022-05-25 2022-08-24 2022-11-16 2023-02-22 2023-05-24 2023-08-23 2023-11-21 2024-02-21 2024-05-22 2024-08-28 2024-11-20 2025-02-26 2025-05-28 2025-08-27 2025-11-19 2026-02-25".split()]; gt = ["2021-04-12 15:30", "2021-11-09 08:00", "2022-03-22 15:00", "2022-09-20 15:00", "2023-03-21 15:00", "2024-03-18 20:00", "2025-03-18 17:00", "2026-03-16 18:00"]
tab("AI coins, Nvidia results", AI, nv); tab("AI coins, Nvidia results since 2023", AI, nv[8:]); tab("AI coins, GTC keynote", AI, gt)
