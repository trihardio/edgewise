"""Rebuild against the lab's files, future-data test, dates, sameness."""
from base import *
R = panel(); A = json.load(open(LAB / "accounts.json"))
print({k: (str(R[k].first_valid_index().date()), str(R[k].last_valid_index().date())) for k in R})
for a, (menu, cap, size) in ACC.items():
    x = chain(R, menu, cap, size); lab = pd.read_csv(LAB / f"returns_{a}.csv", index_col=0, parse_dates=True).ret
    w, m = weights(R, "2027-01-01", menu, cap, size)
    print(f"\n{a}: {show(stats(x))}\n  max daily gap to the lab {np.abs(x - lab).max():.2e} on {len(x)} days, same dates {x.index.equals(lab.index)} | 2027 units gap {max(abs(w[b] - A[a]['units'][b]) for b in w.index):.4f}, money gap {max(abs(m[p] - A[a]['money'][p]) for p in P3):.4f}")
    for y in range(2022, 2027):
        Z = R.copy(); Z.loc[f"{y}-01-01":] = np.random.default_rng(y).normal(0, .5, Z.loc[f"{y}-01-01":].shape)
        assert np.allclose(weights(R, f"{y}-01-01", menu, cap, size)[0], weights(Z, f"{y}-01-01", menu, cap, size)[0])
    print("  weights by year:", {y: weights(R, f"{y}-01-01", menu, cap, size)[0].round(3).to_dict() for y in (2022, 2024, 2025, 2026)})
    full = {y: weights(R, "2026-12-01", menu, cap, size) for y in range(2022, 2027)}
    print("  weights fitted on all data on purpose:", show(stats(chain(R, menu, cap, size, W=full))))
    old = {y: weights(R, f"{max(y - 1, 2022)}-01-01", menu, cap, size) for y in range(2022, 2027)}
    print("  weights a year out of date:", show(stats(chain(R, menu, cap, size, W=old))))
    for d_id, d_us in ((-1, 0), (0, 1), (-1, 1), (1, -1)):
        Z = R.copy(); Z[["vote", "nthree"]] = Z[["vote", "nthree"]].shift(d_id); Z[["engineA", "filing"]] = Z[["engineA", "filing"]].shift(d_us)
        s = stats(chain(Z, menu, cap, size)); print(f"  IDX {d_id:+d} day, US {d_us:+d} day: {s['yr']:.1f}% {s['sharpe']:.2f} {s['fall']:.1f}%", end=" |")
    print()
q = R.loc["2022":END]
for n, k in (("1-day", 1), ("5-day", 5), ("21-day", 21)): print(f"\n{n} correlation 2022-26\n", q[SIX].rolling(k).sum().iloc[::k].corr(min_periods=20).round(2).to_string())
l = R.loc[:END, ["vote", "nthree", "engineA", "filing"]].rolling(21).sum().iloc[::21].corr(min_periods=20).round(2); print("\n21-day, all years\n", l.to_string())
