"""The calm book as it would really be held: SVXY (real prices, dead year 2018 included) with idle money in T-bills. Sizes, worst days, jump test, luck checks, mix with the S&P.
Each January: the best 10% of the 480 gates by past Sharpe; the weight is the share of them that is on. Gate at close t, order at the close of t+1, earns from t+2."""
from calm import *
V = {k: want(k) for k in FAM}; X = pd.DataFrame({k: pnl(w) for k, w in V.items()}).loc["2006-09":]; _, pk = chain(X)
G = pd.concat([pd.DataFrame({k: V[k] for k in pk[y]}).loc[str(y)].mean(axis=1) for y in pk]); G = (G * 10).round() / 10   # steps of a tenth, so small changes are not traded
vol = pd.read_parquet(H.parents[1] / "round19/options/data/yahoo.parquet", columns=["Date", "t", "Adj Close"]); A = vol.pivot(index="Date", columns="t", values="Adj Close").reindex(P.index); sv = A.SVXY.pct_change(fill_method=None)
lev = pd.Series(np.where(P.index < "2018-02-28", 1.0, .5), P.index)      # SVXY was -1x until then, -0.5x since
def etf(g, size, cm=1.0, lag=1):
    """size: short VIX-futures notional per unit of account when all gates are on. SVXY weight = size / its own leverage. Before Oct 2011: futures."""
    w = (g * size / lev).reindex(P.index).fillna(0).shift(lag); held = w.shift(1).fillna(0); r = sv.where(P.index >= "2011-10-10"); base = -(P.vx.fillna(0)) * lev + P.rf - .0095 / 252
    r = r.fillna(base); fin = (1 - held).clip(lower=0) * P.rf + (1 - held).clip(upper=0) * (P.rf + .01 / 252)   # idle cash earns bills; above 1x borrows at bills + 1%
    return (held * r + fin - held.diff().abs().fillna(0) * .0005 * cm).loc["2010":]
def cag(r): return ((1 + r).prod() ** (252 / len(r)) - 1) * 100
def halve(r, n=2000, yrs=5, seed=0):
    g = np.random.default_rng(seed); x = np.log1p(r.to_numpy()); L = 252 * yrs; B = 21; s = g.integers(0, len(x) - B, (n, L // B)); c = np.cumsum(x[s[:, :, None] + np.arange(B)].reshape(n, -1), 1); return float((c.min(1) < np.log(.5)).mean() * 100)
if __name__ == "__main__":
    rf = P.rf.loc["2010":]; s = P.spx.loc["2010":]
    print("average weight", round(G.mean(), 2), "days with any", round((G > 0).mean(), 2), "round trips a year", round(G.diff().abs().sum() / 2 / 17, 1), "episodes", int(((G > 0).astype(int).diff() == 1).sum()))
    for z in (.25, .5, .75, 1.0):
        r = etf(G, z); q = etf(G, z, cm=2); x = r - rf; print(f"size {z}: CAGR {cag(r):.1f} Sharpe {sr(x):.2f} 2019+ {cag(r['2019':]):.1f}/{sr(x['2019':]):.2f} dd {st(r)['dd']} worst {r.min()*100:.1f} on {r.idxmin().date()} | 2x cost CAGR {cag(q):.1f} | chance of halving in 5y {halve(r):.1f}% | a +96% day with all gates on: {-.96*z*100:.0f}%")
    r = etf(G, .5); yr = lambda x: {int(a): round(float((1 + b).prod() - 1) * 100, 1) for a, b in x.groupby(x.index.year)}; print("size .5 by year", yr(r)); print("S&P by year", yr(s)); print("one more day late", round(cag(etf(G, .5, lag=2)), 1), "same close (not allowed)", round(cag(etf(G, .5, lag=0)), 1))
    print("T-bills", round(cag(rf), 1), "| S&P CAGR", round(cag(s), 1), "Sharpe", round(sr(s - rf), 2), "at the book's volatility", round(cag(rf + (s - rf) * (r.std() / s.std())), 1)); al = etf(pd.Series(1., G.index), 1.0); al = rf + (al - rf) * (r.std() / al.std()); print("always short VX at the same volatility", round(cag(al), 1), "Sharpe", round(sr(al - rf), 2))
    one = etf((RV["mix"] < .5).astype(float).loc["2010":], .5); print("VIX key alone, size .5: CAGR", round(cag(one), 1), "Sharpe", round(sr(one - rf), 2), "dd", st(one)["dd"], "2019+", round(sr((one - rf)["2019":]), 2), yr(one))
    J = P.vx.loc["2010":].nlargest(15); held = G.reindex(P.index).fillna(0).shift(2); print("weight held on the 15 worst VIX-futures days:", [(str(d.date()), round(v, 2), round(float(held[d]), 1)) for d, v in J.items()])
    g = np.random.default_rng(5); real = sr(r - rf); a = G.to_numpy(); z = [sr(etf(pd.Series(np.roll(a, g.integers(250, len(a) - 250)), G.index), .5) - rf) for _ in range(500)]; print("random timing: median Sharpe", round(np.median(z), 2), "95th", round(np.quantile(z, .95), 2), "as good", np.mean(np.array(z) >= real))
    e = r - rf; sx = s - rf
    for b in (0, .25, .5, .75): m = rf + sx + b * e / .5; print(f"S&P 1x + book at size {b}: CAGR {cag(m):.1f} Sharpe {sr(m - rf):.2f} dd {st(m)['dd']} | S&P levered to the same volatility: CAGR {cag(rf + sx * (m.std() / s.std())):.1f} dd {st(rf + sx * (m.std() / s.std()))['dd']}")
    A_ = np.c_[np.ones(len(e)), sx]; co, *_ = np.linalg.lstsq(A_, e, rcond=None); res = e - A_ @ co; print("beta to S&P", round(co[1], 2), "alpha %/yr", round(co[0] * 25200, 1), "t", round(co[0] / (res.std() / len(e) ** .5), 2)); r.rename("ret").rename_axis("date").to_csv(H / "data/returns_backfilled.csv")
    print("today", G.tail(3).round(2).to_dict(), {c: round(float(RC[(c, "mix")].dropna().iloc[-1]), 2) for c in C}, "VIX rank", round(float(RV["mix"].iloc[-1]), 2))
