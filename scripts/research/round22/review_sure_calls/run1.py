from rebuild import *
x = load(); m = x[x.index > "2011-10-05"]
print("rows", len(x), x.index[0].date(), x.index[-1].date(), "NaN", x.isna().sum().to_dict())
z = x.index >= "2011-10-05"; b = x.index >= "2018-03-01"
for n, k in (("2011-2018 x2", z & ~b & (x.index < "2018-02-26")), ("2018+ x1.5", b)):
    a = x[k]; L = np.polyfit(a.ix.fillna(0), a.r.fillna(0), 1); print(n, "slope", L.round(3), "corr", round(a.ix.corr(a.r), 3))
a = x[x.index >= "2011-01-05"]; print("VIXY vs index: slope", np.polyfit(a.ix.fillna(0), a.vixy.fillna(0), 1).round(3), "sum log", round(np.log1p(a.ix.fillna(0)).sum(), 2), round(np.log1p(a.vixy.fillna(0)).sum(), 2))
print("VIX3M yahoo vs cboe max gap", (x.v3y - x.v3c).abs().max(), "days >0.5:", ((x.v3y - x.v3c).abs() > .5).sum())
keys, R, W = grid(x); r, p = chain(x, R); r = r[:"2026-12-21"]
print({Y: keys[k] for Y, k in p.items()}); print(stats(r, x)); print(years(r)); print("since 2012", stats(r["2012":], x), "SPY", stats(x.spy["2012":"2026-12-21"], x))
np.savez(D / "grid.npz", R=R, W=W); x.to_pickle(D / "x.pkl"); r.rename("ret").to_csv(D / "mine.csv", index_label="date")
lab = pd.read_csv(Path(__file__).parents[1] / "sure_calls/returns_after_a_scare.csv", index_col=0, parse_dates=True).ret
j = pd.concat([r, lab], axis=1, keys=["a", "b"]).dropna(); print("lab", stats(lab, x), "corr", round(j.a.corr(j.b), 4), "days", len(lab), len(r)); print(years(lab))
