"""Fresh months, luck, greens, market share of the return, for the reviewer's chain"""
from stress_core import *
S = pd.read_parquet(W / "tr.parquet"); base = S[S.have & np.isin(month[S.t], list(RM)) & (S.t <= last) & (S.yr >= 2014)]; c, r = go(base[base.pick]); mo = days.astype("datetime64[M]").astype(str); od = (W.parents[1] / "ndx_earnings/data/min_order.txt").read_text().split()[:32]
q = np.load(W / "base.npz")["qr"][al]; print("chain", stats(r), "corr with QQQ", round(np.corrcoef(r.values, q)[0, 1], 3), "QQQ same sessions Sharpe", round(q.mean() / q.std() * 252 ** .5, 2))
old = np.isin(mo[al], od); fr = np.isin(month[al], list(RM)) & ~old; a = r.values[fr]; print("75 months not looked at: sessions", fr.sum(), "sharpe at 168 a year", round(a.mean() / a.std() * 168 ** .5, 2), "CAGR at 168", round(100 * (np.exp(np.log1p(a).mean() * 168) - 1), 1), "t", round(a[a != 0].mean() / a[a != 0].std() * (a != 0).sum() ** .5, 1))
p = pd.Series(r.values, index=pd.to_datetime(days[al])); wk = p.resample("W").sum(); m_ = p.resample("ME").sum(); print("green days %.0f weeks %.0f months %.0f of the active ones; worst day %.2f; flat sessions %.0f%%" % (100 * (p[p != 0] > 0).mean(), 100 * (wk[wk != 0] > 0).mean(), 100 * (m_[m_ != 0] > 0).mean(), 100 * p.min(), 100 * (p == 0).mean()))
y = years(r); b = max(y, key=y.get); w = r[year[r.index] != b]; print("years", y, "without", b, stats(w))
rng = np.random.default_rng(1); z = []
for _ in range(300): k = c.copy(); k["d"] = rng.choice([-1., 1.], len(k)); x = book(k, sess=al); z.append(x.mean() / x.std() * 252 ** .5)
print("random sides: Sharpe mean %.2f best of 300 %.2f" % (np.mean(z), np.max(z)))
for nm, m in {"long": c.d > 0, "short": c.d < 0, "Nasdaq": c.nas, "NYSE": ~c.nas}.items(): print(nm, stats(book(c[m], sess=al)))
n = c.groupby("t").size(); print("names a day 10/50/90", n.quantile([.1, .5, .9]).tolist(), "gross used, mean", round(np.minimum(1, n * .1).mean(), 2)); print("days with 1 or 2 names:", round((n <= 2).mean(), 2))
nx = go(base[base.pick])[0]; print("trades", len(nx), "names", nx.i.nunique(), "dead share", round(nx.dead.mean(), 3), "dead bps", round(1e4 * nx.h[nx.dead].mean(), 1), "alive", round(1e4 * nx.h[~nx.dead].mean(), 1))
