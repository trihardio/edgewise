"""Last figures of the account without Engine A: green days, margin, halves, the two report sleeves alone, the part of each sleeve, cost at which it breaks even. Writes trials.csv."""
import csv, io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from final import *
print("US DESK (no Engine A)"); x = n; s = pd.Series(1 + x[m], pd.DatetimeIndex(days[m].astype("datetime64[ns]"))); wk, mo = s.resample("W").prod() - 1, s.resample("ME").prod() - 1
print("green days %.1f%% weeks %.0f%% months %.0f%%; worst day %.1f%% (%s), week %.1f%%, month %.1f%%; vol %.1f; beta SPY %.2f; days %d" % (100 * (x[m] > 0).mean(), 100 * (wk > 0).mean(), 100 * (mo > 0).mean(), 100 * x[m].min(), days[m][x[m].argmin()], 100 * wk.min(), 100 * mo.min(), 100 * x[m].std() * 252 ** .5, np.cov(x[m], SPY[m])[0, 1] / SPY[m].var(), m.sum()))
for sm, l in ((1., "100%"), (.5, "50%")): q = sm * vn["inv"] + .3 * vn["hedge"] + .5 * vn["rd"] + .5 * vn["sess"]; print(f"margin, small companies {l}: over equity on {100 * (q[m] > 1).mean():.1f}% of days, most {q[m].max():.2f}")
one = lambda a, tb=True: TB + np.bincount(a[0], a[1] * (a[2] - (TB[a[0]] if tb else 0)), T)
for c in (1., 2.): show(f"Report Day alone, capped, {c:.0f}x", one(rd(W, c), False)); show(f"Session Reports alone, capped, {c:.0f}x", one(ss(V, c))); show(f"both, {c:.0f}x", one(rd(W, c), False) + one(ss(V, c)) - TB)
o1, _ = g(V=None); o2, _ = g(W=None); show("Filing Drift + Report Day", o1); show("Filing Drift + Session Reports", o2); diff(o2, b, "Session Reports over Filing Drift:"); diff(n, o1, "Session Reports over Filing Drift + Report Day:")
for sl in (.0035, .0055, .0085): a = rd(W, 0); show(f"desk when Report Day costs {1e4 * sl:.0f} bps", run(ALL, 3, hedge=Yh, marg=MG, rd=(a[0], a[1], a[2] - sl, a[3]), sess=ss(V, 1))[0])
y1 = days < np.datetime64("2021-07-01"); print("first half %.1f, second half %.1f a year" % tuple(100 * (np.prod(1 + n[m & h_]) ** (252 / (m & h_).sum()) - 1) for h_ in (y1, ~y1)))
rows = [("Filing Drift, versions x fresh x hedge", 54 * 2 + 12), ("Report Day at opening: scores, cuts, costs, sizes", 40), ("Engine A share and tranches", 14), ("Overlooked Results share", 8), ("kept longer 1 to 10 sessions, session reports 1 to 10", 24), ("auction-cost accounts", 10), ("capacity", 8), ("shorts", 9), ("rolling choice", 2), ("portfolio menus", 32), ("final accounts", 14)]
w_ = csv.writer(open(H / "trials.csv", "w", newline="", encoding="utf-8")); w_.writerow(["family", "versions"]); w_.writerows(rows); print("versions tried", sum(r[1] for r in rows))
