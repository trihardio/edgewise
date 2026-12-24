"""Small claims: names new on the list, the last month, shipped rank against the neural rank as an account, and the saved returns file."""
from d1 import *
A = Acc(); days, yr, T = A.days, A.yr, A.T; f = np.load(D / "f20.npy"); S, liq = scores("lab"); A.pool = liq & A.tr; o = A.order(form(S, liq & A.tr, *FORMS["six 5%"]), 3); neu = A.order(np.where(liq, S[0], np.nan), 3)
val = lambda o, f: np.where(o >= 0, np.take_along_axis(f, np.maximum(o, 0), 1), np.nan)
for y0 in (2013, 2015):
    seen = np.zeros_like(o, bool)
    for t in range(20, T): seen[t] = np.isin(o[t], o[t - 20:t])
    v = val(o, f); k = (yr >= y0)[:, None] & np.isfinite(v); print(y0, *[f"{n} n {int((k & m).sum())} mean {100 * v[k & m].mean():.2f} up {100 * (v[k & m] > 0).mean():.1f}" for n, m in (("new on the list", ~seen), ("seen", seen))])
f5 = np.full_like(f, np.nan); f5[:-6] = (A.O[6:] - A.tk[6:]) * .9975 / ((A.O[1:-5] + A.tk[1:-5]) * 1.0015) - 1; a = days.searchsorted(pd.Timestamp("2026-11-27")); w = val(o, f5)[a:T - 6]
print("from 27 November,", len(w), "days, 5 sessions: three", round(100 * np.nanmean(w), 1), "neural three", round(100 * np.nanmean(val(neu, f5)[a:T - 6]), 1), "average liquid", round(100 * np.nanmean(np.where(liq, f5, np.nan)[a:T - 6]), 1))
s = days.searchsorted(pd.Timestamp("2016-01-04"))
for n, od in (("six 5%", o), ("neural alone", neu), ("vote alone", A.order(np.where(liq & (S[1] > 0), S[1], np.nan), 3))):
    for h in (20, 40):
        for g in (0., .4): show(f"{n} h{h} g{g}", fast(A, od, h, g, a=s)[0], days)
L = pd.read_csv(ME.parent / "picks_idx/returns_new_three_account.csv", index_col=0, parse_dates=True).ret; show("the lab's file", L.reindex(days).fillna(0).to_numpy(), days); print("rows", len(L), L.index[0].date(), L.index[-1].date(), "zero days", round((L == 0).mean(), 2)); x = pd.read_parquet(D / "d1_lab.parquet"); m = pd.Series(chain(x)[0], days).reindex(L.index); print("corr of my chain with it: daily", round(L.corr(m), 3), "weekly", round(L.resample("W").sum().corr(m.resample("W").sum()), 3)); q = m[m != 0]; W = lambda p: 100 * (m.groupby(m.index.to_period(p)).sum() > 0).mean(); print("my chain: green days", round(100 * (q > 0).mean(), 1), "weeks", round(W("W"), 1), "months", round(W("M"), 1), "worst day", round(100 * m.min(), 1))
