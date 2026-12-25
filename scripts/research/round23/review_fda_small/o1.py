from sim import *
x = np.load(ME / "data/r_w.npz"); m = pd.Series(x["r"], pd.to_datetime(days[int(x["t0"]):])); tr = pd.read_parquet(ME / "data/tr_w.parquet").drop(columns=["ret", "short", "out"])
r2 = run(tr, mult=2, feemult=2); m2 = pd.Series(r2[0], pd.to_datetime(days[r2[2]:])); m.rename_axis("date").rename("ret").loc["2012":].to_csv(ME / "returns_drug_news_short_rebuilt.csv")
st = lambda r: (round(100 * (np.prod(1 + r) ** (252 / len(r)) - 1), 1), round(r.mean() / r.std() * 252 ** .5, 2), round(100 * (1 - (np.cumprod(1 + r) / np.maximum.accumulate(np.cumprod(1 + r))).min()), 1))
for p in ("aggressive", "steady"):
    d = pd.read_csv(RS / f"round22/portfolio/returns_{p}.csv"); d.columns = ["date", "ret", *d.columns[2:]]; s = pd.Series(d.ret.values, pd.to_datetime(d.date)); k = m.reindex(s.index).fillna(0); k2 = m2.reindex(s.index).fillna(0); s, k, k2 = (v[v.index <= m.index[-1]] for v in (s, k, k2)); print(p, s.index[0].date(), s.index[-1].date(), len(s), "plan", st(s), "+half", st(s + .5 * k), "+half at 2x", st(s + .5 * k2), "book alone", st(k[k.index.dayofweek < 5]), "weekly corr", round(s.resample("W").sum().corr(k.resample("W").sum()), 2))
    # what a year of the plan loses in its bad months, and the book in the same months
    w = s.resample("ME").sum(); b = k.resample("ME").sum(); i = w.nsmallest(8).index; print("  plan's 8 worst months", (100 * w[i].mean()).round(1), "book then", (100 * b[i].mean()).round(2))
for a, b in (("2012", "2018"), ("2019", "2026"), ("2022", "2026")): v = m.loc[a:b]; print(a, b, st(v), "t", round(v.mean() / v.std() * len(v) ** .5, 1))
w = m.loc["2012":]; print("months up", round((w.resample("ME").sum() > 0).mean(), 2), "worst day", w.idxmin().date(), round(100 * w.min(), 1)); y = w.groupby(w.index.year).apply(lambda q: np.prod(1 + q) - 1); z = w[w.index.year != y.idxmax()]; print("without best year", st(z)); 
v = m2.loc["2012":]; print("2x costs 2012 on", st(v), "by year", (100 * v.groupby(v.index.year).apply(lambda q: np.prod(1 + q) - 1)).round(0).to_dict()); print("2012 on", st(w), (100 * y).round(1).to_dict())
