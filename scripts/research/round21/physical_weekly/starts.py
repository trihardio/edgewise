"""The yearly choice made at the start of each of the twelve months instead of January, and positions moved only once a week on each weekday."""
from book import *
P = pool(F); cols = sorted({c for W, _ in P.values() for c in W}); Y2 = pd.DataFrame({k: v[1] for k, v in P.items()}); Y2 = Y2.where(Y2 != 0); out = {}
for m in range(1, 13):
    O = pd.DataFrame(0., DAYS, cols)
    for yr in range(1994, 2027):
        a = pd.Timestamp(yr, m, 1); b = a + pd.DateOffset(years=1); z = Y2[:a - pd.Timedelta(days=4)]; n = z.count(); s = (z.mean() / z.std() * ANN)[n > 850]
        if not len(s): continue
        g = s[s > 0].nlargest(int(np.ceil(len(s) / 3))).index; t = (DAYS >= a) & (DAYS < b)
        for k in g: O.loc[t, P[k][0].columns] += P[k][0].loc[t].to_numpy() / len(g)
    y = run(scale(O))["1995":]; out[m] = (round(sr(y), 2), stat(y)["cagr"], stat(y)["dd"])
print("chosen each year in month m: Sharpe, a year above bills, worst fall", out, "mean", np.round(np.mean(list(out.values()), axis=0), 2))
Q = pd.read_parquet(D / "book_w.parquet"); w = {}
for d in range(5):
    q = Q.where(pd.Series(DAYS.dayofweek == d, DAYS), axis=0).ffill(limit=8).fillna(0); y = run(q); y2 = run(q, k=2.); w["Mon Tue Wed Thu Fri".split()[d]] = (stat(live(y)), round(sr(live(y2)), 2))
print("sized once a week:", w)
