"""2. Attacks on the tested accounts: later data in the weights, dates, one book or year, best days, costs, correlations, old against new forms, books picked each January, random menus."""
from own import *
R = panel(); R2 = panel(True); S = lambda x: tuple(float(stats(x)[k]) for k in ("yr", "dd")); rng = np.random.default_rng(5); y = (1 + R.loc["2022":END, SIX]).groupby(R.loc["2022":END].index.year).prod() - 1
print("books by year, % in dollars\n", (100 * y).round(0).astype(int).T.to_string())
r5 = R.loc["2022":END, SIX]; W = (1 + r5).resample("W").prod() - 1; print("weekly correlations since July 2024\n", W["2024-07-01":].corr().round(2).to_string()); al = {a: chain(R, SIX, *v) for a, v in ACC.items()}
bad = W["2024-07-01":].loc[lambda d: d.mul([.2, .15, .16, .1, .08, .31]).sum(axis=1).nsmallest(12).index]; print("the 12 worst weeks since July 2024, mean by book %", (100 * bad.mean()).round(1).to_dict())
for a, b in (("2020-02-20", "2020-03-23"), ("2022-04-04", "2022-06-17"), ("2025-04-01", "2025-04-08"), ("2025-10-10", "2025-10-11"), ("2026-10-12", "2026-10-20")): print("  ", a, b, (100 * ((1 + R.loc[a:b, SIX]).prod() - 1)).round(1).to_dict(), "| accounts", {k: round(100 * float((1 + x[a:b]).prod() - 1), 1) for k, x in al.items()})
for a, (cap, fc, fu) in ACC.items():
    x = al[a]; leak = 0.
    for yr in range(2022, 2027): Z = R.copy(); k = Z.index >= f"{yr}-01-01"; Z.loc[k] = rng.normal(0, .05, (k.sum(), Z.shape[1])); leak = max(leak, float((weights(R, yr, SIX, cap, fc, fu)[0] - weights(Z, yr, SIX, cap, fc, fu)[0]).abs().max()))
    def sh(i, u, c): Z = R.copy(); Z[["vote_new1", "three_new"]] = Z[["vote_new1", "three_new"]].shift(i); Z[["engineA", "fresh_d"]] = Z[["engineA", "fresh_d"]].shift(u); Z[["flowc", "lean_two"]] = Z[["flowc", "lean_two"]].shift(c); return S(chain(Z, SIX, cap, fc, fu, R_w=R))
    print(f"\n== {a}", S(x), "| weights move with noise in later data", leak, "| 2x costs", stats(chain(R2, SIX, cap, fc, fu)), "\n   dates: IDX -1 US +1", sh(-1, 1, 0), "IDX +1 US -1", sh(1, -1, 0), "coins +1", sh(0, 0, 1), "coins -1", sh(0, 0, -1))
    print("   without a book", {n: S(chain(R, [k for k in SIX if k != n], cap, fc, fu)) for n in SIX}, "\n   without the best 10 / 20 days", [round(100 * float((1 + x.drop(x.nlargest(k).index)).prod() ** (365 / len(x)) - 1), 1) for k in (10, 20)], "| 2022-23 only", round(100 * float((1 + x["2022":"2023"]).prod() ** .5 - 1), 1))
    print("   green at 2x costs", {k: v for k, v in green(chain(R2, SIX, cap, fc, fu)).items() if k in ("day", "week", "month", "run_day", "run_week", "run_month")}, "| lag-1 day correlation", round(float(x.autocorr()), 2), "| US borrowing at 8% not 5.5%", S(chain(R, SIX, cap, fc, fu, fin=.08)))
