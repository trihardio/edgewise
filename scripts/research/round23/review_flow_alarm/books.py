"""Real days of every book in the round 22 panel (survivors and weak ones): what a book earned while the alarm had it out, against bills and against the same number of days out at another time."""
from rule import *
R = pd.read_parquet(H.parents[1] / "round22/portfolio/data/R.parquet").loc[:"2026-11-30"]; rows = []; g = np.random.default_rng(5)
for b in R:
    r = R[b].dropna(); r = r[r.index >= r[r != 0].index[0]]
    if len(r) < 700: continue
    x = r.to_numpy(); s5 = r.rolling(5).sum().expanding(200).std().shift(1).to_numpy() * 73 ** .5; ok = np.isfinite(s5); s = np.cumsum(x); f = np.maximum(np.maximum.accumulate(s), 0) - s; h = True; on = np.ones(len(x), bool)
    for i in range(len(x) - 1):
        if ok[i]:
            if h and f[i] > 1.25 * s5[i]: h = False
            elif not h and f[i] < .625 * s5[i]: h = True
        on[i + 1] = h
    o = ~on; vol = x.std() * 365 ** .5; ex = x - BILL; pl_ = [ex[np.roll(o, int(k))].sum() for k in g.integers(1, len(x), 200)]
    rows.append(dict(book=b, years=len(x) / 365, sharpe=x.mean() / x.std() * 365 ** .5, out=100 * o.mean(), stops=int((o[1:] & ~o[:-1]).sum()), out_sum=100 * ex[o].sum(), out_yr=36500 * ex[o].mean() if o.any() else np.nan, all_yr=36500 * ex.mean(), sh_out=ex[o].mean() / x.std() * 365 ** .5 if o.any() else np.nan, luck=100 * np.mean(pl_), rank=np.mean(np.array(pl_) < ex[o].sum())))
d = pd.DataFrame(rows).set_index("book"); d.to_csv(O / "books.csv"); s = d[d.stops > 0]
print(len(d), "books,", len(s), "ever stopped,", int(d.stops.sum()), "stops | mean yearly return over bills while out", round(s.out_yr.mean(), 1), "median", round(s.out_yr.median(), 1), "| all days", round(s.all_yr.mean(), 1), "| Sharpe while out, middle", round(s.sh_out.median(), 2), "all days", round(s.sharpe.median(), 2), "| share of books that lost against bills while out", round((s.out_sum < 0).mean(), 2), "| rank against shifted days, middle", round(s["rank"].median(), 2))
for nm, k in (("sharpe under 0.6", s.sharpe < .6), ("0.6 to 1.2", s.sharpe.between(.6, 1.2)), ("over 1.2", s.sharpe > 1.2)): print(nm, k.sum(), "books, out", round(s[k].out.mean()), "% | while out", round(s[k].out_yr.mean(), 1), "all days", round(s[k].all_yr.mean(), 1), "| lost while out", round((s[k].out_sum < 0).mean(), 2))
print(d.loc[["flowc", "vote_new1", "three_new", "engineA", "fresh_d", "flow1"]].round(2).to_string())
