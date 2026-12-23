"""Holder types, the index over 31 years, buy and hold, concentration and paired tests of the claimed chain."""
from core import *
sh = lambda x, a="2021-01-01", z="2026-12-23": tuple(float(stats(x, a, z)[k]) for k in ("cagr", "sh", "dd"))
T = lambda s: round(float(s.mean() / s.std() * len(s) ** .5), 2)
A = "2010-12-01" if YAHOO else "2021-01-01"; I = [q - 1 for q in QS if DAYS[q] >= pd.Timestamp(A) and q >= 241 and DAYS[q] <= pd.Timestamp("2020-12-01" if YAHOO else "2026-12-31")]; era = ("2011-01-01", "2020-12-31") if YAHOO else ("2021-01-01", "2026-12-23")
print("ERA", era, len(I)); H = {}
for col in [c for c in K.columns if c.startswith(("Local", "Foreign"))] + ["ltot", "ftot"]:
    tab = K.pivot_table(index="asof", columns="code", values=col, aggfunc="sum"); H[col] = sh(run([(i, list((rk(held(i, u, tab)) + mom(i, u)).dropna().sort_values(ascending=False, kind="stable").index)) for i in I for u in [universe(i)]])[0], *era)
o = pd.Series({k: v[1] for k, v in H.items()}).sort_values(ascending=False); print("holder type + momentum, Sharpe", o.to_dict()); print("mean", round(o.mean(), 2), "CAGR mean", round(np.mean([v[0] for v in H.values()]), 1))
print("momentum alone", sh(run([(i, list(score(i, "mom").index)) for i in I])[0], *era), "custodian", H["Foreign IB"])
# equal-weight liquid market in the same windows with the same costs
m = sum(run([(i, list(universe(i)))], n=len(universe(i)), acct=1e10)[0] for i in I); print("all liquid names, same windows, after costs", sh(m, *era))
if not YAHOO:
    lab = [(i, list(score(i, "val+mom" if DAYS[i] < pd.Timestamp("2021-12-01") else "fib+mom").index)) for i in I]; r, t = run(lab); print("claimed picks", sh(r))
    w = t.sort_values("pnl", ascending=False); print("best 5 of", len(t), [(a, str(b.date()), round(c, 2)) for a, b, c in zip(w.code[:5], w.buy[:5], w.ret[:5])], "share", round(w.pnl[:5].sum() / w.pnl.sum(), 2), "median", round(t.ret.median() * 100, 2))
    q = t.groupby("dec").pnl.sum(); print("quarter", round(q.mean() * 100, 2), "t", T(q), "without best 2 quarters", round(q.sort_values()[:-2].mean() * 100, 2), "wins", int((q > 0).sum()))
    c = (1 + r["2021":]).groupby(r["2021":].index.year).prod(); best = c.idxmax(); n = c.drop(best); print("without", best, round((n.prod() ** (1 / len(n)) - 1) * 100, 1))
    v = q.values[np.random.default_rng(1).integers(0, len(q), (4000, len(q)))]; g = (1 + v).prod(1) ** (1 / 6) - 1; print("bootstrap CAGR 5/50/95", np.quantile(g, [.05, .5, .95]).round(3))
    x = pd.read_parquet(D.parents[4] / "data/cache/brief/index_history.parquet"); c = x.close[x.close > 0]; d = c.pct_change(); print("index", str(c.index[0].date()), str(c.index[-1].date()), "biggest days", d.abs().nlargest(3).round(3).to_dict().values())
    qs = d.index.to_period("Q"); n = pd.Series(d.values, d.index).groupby(qs).cumcount() + 1; first = d[(n >= 2) & (n <= 16)]; rest = d[(n > 16) | (n < 2)]
    for a, b in ((1995, 2000), (2000, 2010), (2010, 2021), (2021, 2027)):
        e = (first.index.year >= a) & (first.index.year < b); s = (1 + first[e]).groupby(first[e].index.to_period("Q")).prod() - 1; f = (rest.index.year >= a) & (rest.index.year < b)
        print(a, b - 1, "sessions 2-16: %.2f%% a window t %.1f n %d; annual rate other days %.1f%%" % (s.mean() * 100, T(s), len(s), rest[f].mean() * 24200))
    y = c["2020-12-30":]; print("index buy and hold 2021-26", round(((y.iloc[-1] / y.iloc[0]) ** (1 / 5.98) - 1) * 100, 1))
