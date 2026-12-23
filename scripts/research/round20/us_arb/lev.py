"""Winter Shield with borrowed money all year, and by year; month and worst stretches."""
from cef import *
b = pd.read_csv(H / "returns_winter_shield.csv", parse_dates=["date"]).set_index("date").ret; BIL = pd.read_parquet(D / "yh/BIL.parquet").adj.pct_change().reindex(b.index).fillna(0); rg = np.random.default_rng(2)
def half(v, n=3000):
    v = v.to_numpy(); bad = 0
    for _ in range(n): s = rg.integers(0, len(v) - 21, 60); e = np.cumsum(np.log1p(v[(s[:, None] + np.arange(21)).ravel()])); bad += (np.exp(e - np.maximum.accumulate(np.maximum(e, 0))) < .5).any()
    return 100 * bad / n
for L in (1, 1.5, 2): z = L * b - (L - 1) * (BIL + .015 / 252); show(f"{L}x (winter {2*L}x)", z); print("   chance of losing half within five years %.1f%%" % half(z))
print(yrs(b)); e = (1 + b).cumprod(); dd = 1 - e / e.cummax(); i = dd.idxmax(); print("worst fall", (e[:i].idxmax()).date(), "to", i.date(), "back at the top", next((str(d.date()) for d in e[i:].index if e[d] >= e[:i].max()), "not yet")); m = (1 + b).resample("ME").prod() - 1; print("months up %.0f%%, worst month %.1f%% (%s)" % (100 * (m > 0).mean(), 100 * m.min(), str(m.idxmin().date()))); S = pd.read_parquet(D / "yh/SPY.parquet").adj.pct_change().reindex(b.index).fillna(0); print("beta to SPY %.2f correlation %.2f" % (b.cov(S) / S.var(), b.corr(S))); md = b.index.month * 100 + b.index.day; w = (md >= 1215) | (md <= 131); r = (1 + b[w]).groupby(b[w].index.year + (b[w].index.month == 12)).prod() - 1; print("winter windows at 2x:", " ".join(f"{str(k)[2:]}:{100*v:+.0f}" for k, v in r.items())); print("SPY sized to the same volatility:", st((S * b.std() / S.std() + (1 - b.std() / S.std()) * BIL)), "bills", st(BIL)["cagr"])
