"""CALM, NOT ASLEEP: the claimed book. python final.py            (prints every number of the report, writes returns_calm_not_asleep.csv)
Gate: rank(x, w) = share of the last w closes at or below today's x (w = 126, 252, 504 days, or the mean of 252 and 126). VIX rank and a stock-correlation rank (21- and 63-day average pair
correlation of the 9 old sector SPDRs, Cboe COR1M, Cboe COR3M, or the mean of the four ranks). A version = window, correlation measure, VIX side and limit (.3 to .7), correlation side
and limit (.2 to .7), long or short VIX futures: 4,800 versions. Each January keep the 2% (96) with the best Sharpe since Sept 2006, all corners and both directions allowed.
Weight = share of the kept versions that say short, minus the share that say long, never below zero, in steps of a tenth. Known at close t, SVXY traded at the close of t+1, earns from t+2."""
import sys
from calm import *
import book as K
def versions(meas=C + ("mean4",)):
    vx = P.vx.fillna(0).to_numpy("float32"); cols, W, A = [], [], []
    for w in WIN:
        for c in meas:
            rv, rc = RV[w].to_numpy(), RC[(c, w)].to_numpy()
            for vs, vt, cs, ct, d in itertools.product((-1, 1), (.3, .4, .5, .6, .7), (-1, 1), (.2, .3, .4, .5, .6, .7), (-1, 1)):
                g = ((rv * vs > vt * vs) & (rc * cs > ct * cs)).astype("float32"); h = np.r_[0, g[:-1]] * Z; hh = np.r_[0, h[:-1]]
                cols.append((w, c, vs, vt, cs, ct, d)); W.append(g * d); A.append((d * hh * vx - (np.abs(np.diff(h, prepend=0)) * .001 + h * .0001)).astype("float32"))
    i = P.index.searchsorted(pd.Timestamp("2006-09-01")); return cols, np.array(W, "float32")[:, i:], np.array(A)[:, i:], P.index[i:]
def weights(cols, W, X, ix, share=.02, first=2010):
    n = max(1, int(len(cols) * share)); w = np.zeros(len(ix)); y_ = ix.year; pk = {}
    for y in range(first, 2027):
        p = X[:, y_ < y]; s = np.where((p != 0).sum(1) > 60, p.mean(1) / np.maximum(p.std(1), 1e-9), -9); q = np.argsort(-s)[:n]; w[y_ == y] = W[q][:, y_ == y].mean(0); pk[y] = [cols[i] for i in q]
    g = -pd.Series(w, ix).loc[str(first):]; return (g.clip(lower=0) * 10).round() / 10, pk
yr = lambda x: {int(a): round(float((1 + b).prod() - 1) * 100, 1) for a, b in x.groupby(x.index.year)}
if __name__ == "__main__":
    v = versions(); G, pk = weights(*v); rf = P.rf.loc["2010":]; s = P.spx.loc["2010":]; r = K.etf(G, .5); e = r - rf
    line = lambda n, r: print(f"{n:44s} CAGR {K.cag(r):.1f} Sharpe {sr(r - rf):.2f} | 2019+ {K.cag(r['2019':]):.1f} / {sr((r - rf)['2019':]):.2f} | dd {st(r)['dd']} worst {r.min()*100:.1f}")
    line("BOOK, size .5 (SVXY at most 100%)", r); print(yr(r)); line("  2x costs", K.etf(G, .5, cm=2)); line("  4x costs", K.etf(G, .5, cm=4)); line("  one more day late", K.etf(G, .5, lag=2))
    for z in (.25, .75, 1.0): line(f"  size {z}", K.etf(G, z)); print("     chance of losing half within 5 years, history resampled:", round(K.halve(K.etf(G, z)), 1), "%; one +96% day at full weight:", round(-96 * z), "%")
    b = max(yr(r), key=yr(r).get); x = r[r.index.year != b]; print("without the best year", b, round(K.cag(x), 1)); x = r[~r.index.year.isin([2010, 2012])]; print("without 2010 and 2012", round(K.cag(x), 1))
    for sh in (.0002, .005, .02, .05, .1): line(f"  keep the best {sh:.2%}", K.etf(weights(*v, share=sh)[0], .5))
    m = [i for i, c in enumerate(v[0]) if c[1] in ("SC21", "SC63")]; g2, _ = weights([v[0][i] for i in m], v[1][m], v[2][m], v[3]); line("  sector correlation only (no Cboe back-history)", K.etf(g2, .5))
    m = [i for i, c in enumerate(v[0]) if c[5] == .2 and c[4] == 1]; g3, _ = weights([v[0][i] for i in m], v[1][m], v[2][m], v[3], share=.1); 
    vo = {(w, vt): ((RV[w] < vt) * 1.) for w in WIN for vt in (.3, .4, .5, .6, .7)}; XV = pd.DataFrame({k: pnl(q) for k, q in vo.items()}).loc["2006-09":]; gv = pd.concat([pd.DataFrame({k: vo[k] for k in chain(XV, how=.1)[1][y]}).loc[str(y)].mean(axis=1) for y in range(2010, 2027)]); line("  VIX key alone, same yearly choice", K.etf(gv, .5))
    line("S&P 500", s); line("S&P at the book's volatility", rf + (s - rf) * (r.std() / s.std())); al = K.etf(pd.Series(1., G.index), .5); line("always short (SVXY held all the time)", al); line("  the same at the book's volatility", rf + (al - rf) * (r.std() / al.std())); print("T-bills", round(K.cag(rf), 1))
    g = np.random.default_rng(5); a = G.to_numpy(); z = np.array([sr(K.etf(pd.Series(np.roll(a, g.integers(250, len(a) - 250)), G.index), .5) - rf) for _ in range(1000)]); print("random timing of the same weights: median Sharpe", round(np.median(z), 2), "95th", round(np.quantile(z, .95), 2), "share as good", (z >= sr(e)).mean())
    sx = s - rf; A_ = np.c_[np.ones(len(e)), sx]; co, *_ = np.linalg.lstsq(A_, e, rcond=None); res = e - A_ @ co; print("beta to S&P", round(co[1], 2), "alpha %/yr", round(co[0] * 25200, 1), "t", round(co[0] / (res.std() / len(e) ** .5), 2))
    held = G.reindex(P.index).fillna(0).shift(2); J = P.vx.loc["2010":].nlargest(20); print("average weight", round(held["2010":].mean(), 2), "| weight on the 20 worst days for a short:", [(f"{d:%y-%m-%d}", round(q, 2), round(float(held[d]), 1)) for d, q in J.items()])
    ep = ((G > 0).astype(int).diff() == 1); print("episodes", int(ep.sum()), "days held", int((held["2010":] > 0).sum()), "round trips a year", round(G.diff().abs().sum() / 2 / 17, 1)); blk = e.groupby((~(G.shift(2).fillna(0) > 0)).cumsum()[G.shift(2).fillna(0) > 0]).sum(); print("spells", len(blk), "win rate", round((blk > 0).mean() * 100, 1), "average %", round(blk.mean() * 100, 2), "best 5 spells share of profit", round(blk.nlargest(5).sum() / blk.sum(), 2), "worst spell", round(blk.min() * 100, 1))
    for q in (0, .25, .5): m = rf + sx + (K.etf(G, q) - rf if q else 0); line(f"S&P 1x plus the book at size {q}", m); line("   S&P geared to the same volatility", rf + sx * (m.std() / s.std()))
    print("fixed plain gate 2006-09 to 2009 (before the chain):", round(sr(pnl(((RV['mix'] < .5) & (RC[('mean4', 'mix')] > .3)) * 1.).loc["2006-09":"2009"]), 2)); f = ((RV["mix"] < .5) & (RC[("mean4", "mix")] > .3)).shift(2); print("plain gate on 27 Feb 2007 (VIX futures", round(P.vx["2007-02-27"], 2), "):", bool(f["2007-02-27"]), "| 15 Oct 2014, 5 Feb 2018, 5 Aug 2024:", [bool(f[d]) for d in ("2014-10-15", "2018-02-05", "2024-08-05")])
    r.rename("ret").rename_axis("date").to_csv(H / "data/returns_backfilled.csv"); G.rename("weight").to_csv(H / "data/weight.csv"); print("picks 2026", pk[2026][:4]); print("latest weights", {f"{d:%m-%d}": round(float(q), 1) for d, q in G.tail(5).items()})
