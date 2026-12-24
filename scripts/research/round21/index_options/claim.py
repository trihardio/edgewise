"""THE CLAIMED BOOK: strict publication dates, and no special refit month: the weight is the average of the twelve books that refit on the first of January, February ... December.
Writes returns_calm_not_asleep.csv (the backfilled version moves to data/), data/weight_published.csv and the numbers of the report."""
import sys; sys.argv = sys.argv[:1] + ["import"] if len(sys.argv) == 1 else sys.argv
import re, pathlib
src = (pathlib.Path(__file__).parent / "check.py").read_text().split("if len(sys.argv) == 1:")[0]; exec(src)   # shortcut: shares check.py's definitions without running its report
G = sum(roll(m) for m in range(1, 13)) / 12; G = (G * 10).round() / 10; r = K.etf(G, .5); e = r - rf; sx = s - rf
line("CLAIMED, size .5", r); print(yr(r)); b = max(yr(r), key=yr(r).get); print("without best year", b, round(K.cag(r[r.index.year != b]), 1), "| 2x costs", round(K.cag(K.etf(G, .5, cm=2)), 1), "| a day later", round(K.cag(K.etf(G, .5, lag=2)), 1), "Sharpe", round(sr(K.etf(G, .5, lag=2) - rf), 2))
line("S&P at its volatility", rf + sx * r.std() / s.std()); line("S&P 500", s); print("bills", round(K.cag(rf), 1), "since 2019", round(K.cag(rf["2019":]), 1), "| extra over S&P %/yr, t", alpha(e, sx), "beta", round(e.cov(sx) / sx.var(), 2), "corr", round(e.corr(sx), 2))
w = (G * .5 / K.lev.reindex(G.index)); print("SVXY share of the account: mean", round(w.mean(), 2), "max", w.max(), "| round trips a year (full weight)", round(G.diff().abs().sum() / 2 / 17, 1))
# worst case: the real two days 5-6 Feb 2018 with every version on, in today's fund (-0.5x) and in futures
v = P.vx["2018-02-05":"2018-02-06"].to_numpy(); print("VIX futures on 5 and 6 Feb 2018", v.round(3))
for z in (.1, .25, .5, .75, 1.):
    x = K.etf(G, z); hw = 2 * z * (1 - .5 * v[0]) - 2 * z; worst = np.sort(x.to_numpy())[:3] * 100; print(f"size {z}: SVXY up to {2*z:.0%} | CAGR {K.cag(x):.1f} dd {st(x)['dd']} vol {x.std()*1587:.1f} | three worst days {worst.round(1)} | halved in 5y {K.halve(x):.1f}% | 5 Feb 2018 at full weight, -0.5x fund {hw*100:.0f}%, -1x futures {-v[0]*z*100:.0f}%")
for q in (.1, .25, .5): m = rf + sx + K.etf(G, q) - rf; line(f"S&P 1x + book at size {q}", m); line("   S&P geared to the same volatility", rf + sx * m.std() / s.std()); print("   five-year blocks, mix minus geared S&P % a year", [round(((m - (rf + sx * m.std() / s.std())).loc[a:c]).mean() * 25200, 1) for a, c in (("2010", "2014"), ("2015", "2018"), ("2019", "2022"), ("2023", "2026"))])
held = G.reindex(P.index).fillna(0).shift(2); on = held["2010":] > 0; k = (~on).cumsum()[on]; blk = e.groupby(k).sum(); print("spells", len(blk), "win %", round((blk > 0).mean() * 100, 1), "best 5 share", round(blk.nlargest(5).sum() / blk.sum(), 2), "worst", round(blk.min() * 100, 1), "days", int(on.sum()), "| latest", G.tail(4).to_dict())
print("weight on the 20 worst futures days", [round(float(held[d]), 1) for d in P.vx.loc["2010":].nlargest(20).index])
h = np.random.default_rng(5); a = G.to_numpy(); z = np.array([sr(K.etf(pd.Series(np.roll(a, h.integers(250, len(a) - 250)), G.index), .5) - rf) for _ in range(1000)]); print("random timing: median", round(np.median(z), 2), "95th", round(np.quantile(z, .95), 2), "as good", (z >= sr(e)).mean())
r.rename("ret").rename_axis("date").to_csv(H / "returns_calm_not_asleep.csv"); G.rename("weight").to_csv(H / "data/weight_published.csv")
