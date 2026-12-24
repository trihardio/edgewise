from eng import *
U = uni(); print("coins a day", U.sum(1)[idx >= "2024-01-01"].mean(), "with gate", (U & np.isfinite(lag(OI)))[idx >= "2024-01-01"].sum(1).mean())
cov = pd.Series((U & np.isfinite(lag(OI))).sum(1) / np.maximum(U.sum(1), 1), idx)["2023-11":]; print("coverage by year", cov.groupby(cov.index.year).mean().round(3).to_dict())
fs = lambda n: -lag(roll(L - S, n) / roll(OI, n))
rankU = lambda x: rk(np.where(U, x, np.nan))
f1a = np.nanmean([rankU(fs(n)) for n in (7, 14, 30)], axis=0); f1b = np.mean([fs(n) for n in (7, 14, 30)], axis=0)
heads = np.where((LU + SU) > 0, LU + SU, np.nan); f2 = lag(roll(np.log(np.where(OI > 0, OI, np.nan) / heads), 5)); f3 = -lag(roll(np.log(np.where((LU > 0) & (SU > 0), LU / SU, np.nan)), 5))
for nm, f1 in (("rank-mean", f1a), ("raw-mean", f1b)):
    x = rankU(f1) + rankU(f2) + rankU(f3); W = book(x, U)
    print(nm); print("  net   ", st(sim(W))); print("  gross ", st(sim(W, 0, fund=False))); print("  2x    ", st(sim(W, 2))); print("  drift ", st(sim(W, drift=True))); print("  nofund", st(sim(W, fund=False)))
    WL = np.vstack([W[:1] * 0, W[:-1]]); print("  late  ", st(sim(WL)))
for nm, x in (("forced", rankU(f1a)), ("head", f2), ("fade", f3)): W = book(x, U); print(nm, st(sim(W)))
print("fresh 101-200"); U = uni(101, 200); x = rankU(np.nanmean([rankU(fs(n)) for n in (7, 14, 30)], axis=0)) + rankU(f2) + rankU(f3); print("  net", st(sim(book(x, U)))); print("  drift", st(sim(book(x, U), drift=True)))
