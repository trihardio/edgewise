"""How much money must stand on the exchange if the exchange takes every short away inside a crash like 10 October 2025 and the longs are kept? The day's minute prices on the netted book of every day from July 2025 to January 2026 (coins as they were held). k = share on the exchange, L = size.
Liquidated (balance under 3% of positions at a minute low) = that share is lost for good. Otherwise the loss is the end of the day. m = minute the shorts go: every minute 21:00 to 21:30 in which they are in profit."""
from rules import *
j, lo, hi, c = day("2025-10-10"); n = AF * Wf0 + AL * Wl0; T = range(DAYS.get_loc(pd.Timestamp("2025-07-01")), DAYS.get_loc(pd.Timestamp("2026-01-31"))); M = np.arange(1260, 1290); o = []
suffix = np.minimum.accumulate
for t in T:
    w = n[t][j]; p, s = np.maximum(w, 0), np.minimum(w, 0); Ll, Lc, Sc = lo @ p, c @ p, c @ s; g = p.sum(); need = np.array([-(Sc[m] + Ll[m:].min()) for m in M]) + .03 * g; end = np.array([-(Sc[m] + Lc[-1]) for m in M]); o.append((need, end))
need, end = (np.array([x[i] for x in o]) for i in (0, 1)); print("days", len(o), "minutes", len(M)); rows = []
for L in (1., 2., 2.25, 2.5, 3.):
    for k in (1., .7, .6, .5, .4, .3): dead = L * need > k; loss = np.where(dead, k, L * end); rows.append(dict(L=L, k=k, liq_any=round(100 * dead.mean()), liq_worst=round(100 * dead.any(1).mean()), mean_loss=round(100 * loss.mean(), 1), worst_minute=round(100 * loss.max(1).mean(), 1), p95=round(100 * np.percentile(loss, 95), 1)))
q = pd.DataFrame(rows); q.to_csv(H / "e5_keep.csv", index=False); print(q.to_string()); print("end of day at 1x, all shorts lost at the worst minute, longs kept: mean over days", round(100 * end.max(1).mean(), 1), "worst day", round(100 * end.max(), 1), "| deepest mark, mean", round(100 * (need.max(1)).mean(), 1))
