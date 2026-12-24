"""Margin at the US broker and on the crypto exchanges, day by day, for each size. Margin rates are round assumptions from memory (brokers publish their own): 3x funds 90%, small company shares 50 or 100%, IWM short 30%."""
from mix22 import *
R, R2, T, D = data(); fd = np.load(R22 / "review_us_books_2/data/fd1.npz"); d = pd.to_datetime(pd.read_csv(R22 / "review_us_books_2/returns_filing_drift_fresh_hedged_rebuilt.csv").date); v = pd.Series(fd["l_vL"][-len(d):], pd.DatetimeIndex(d))
print("Filing Drift, fresh news: share of its money in shares since 2016: mean", round(float(v.mean()), 2), "since 2022", round(float(v["2022":].mean()), 2), "days over half %", round(100 * float((v["2022":] > .5).mean()), 1), "over 0.75 %", round(100 * float((v["2022":] > .75).mean()), 1), "most", round(float(v.max()), 2))
for fu in (1., 1.25, 1.5, 2.):
    w, m = alloc(R, 2027, N6, C40, 2., fu); a, f = w["engineA"] / m["us"], w[FN] / m["us"]; o = {}
    for r in (.5, 1.): q = a * .9 + f * v["2022":] * (r + .3); o[f"small caps at {100*r:.0f}% margin"] = dict(middle=round(100 * float(q.median())), most=round(100 * float(q.max())), days_over_100=round(100 * float((q > 1).mean()), 1))
    print(f"US size {fu}: per dollar at the broker Engine A {a:.2f}, Filing Drift {f:.2f} | margin used, % of the money there:", o)
for fc in (1., 1.5, 2., 2.25, 2.5, 3., 4.): w, m = alloc(R, 2027, N6, C40, fc); print(f"crypto {fc}x: positions per crypto dollar {gross(w, m):.1f}, left of each crypto dollar at the worst prices of 10 Oct 2025 {1 - lost(w, m):.2f}, so positions stand at {gross(w, m) / max(1 - lost(w, m), .01):.1f}x what is left")
