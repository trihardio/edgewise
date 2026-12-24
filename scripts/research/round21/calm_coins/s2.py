"""Where does it break? Which coins cost the short side most, and the spread of the fifths month by month in simple and log terms."""
from lib import *

P = perps()
S = P.sig("vol90")
for top in (100, 200):
    L, K = legs(P, S, P.uni(top))
    x, tu, by = run(P, .5 * L - .5 * K, parts=True)
    b = pd.DataFrame(by, P.idx, P.cols)
    w = b.groupby(b.index.to_period("M")).sum().stack().sort_values()
    print(top, "worst coin-months:", [(str(a), c, round(v * 100)) for (a, c), v in w.head(12).items()])
    # no-compounding view: mean 28-day return of each leg, equal parts, by year
    r28 = np.vstack([P.o[28:] / P.o[:-28] - 1, np.full((28, P.o.shape[1]), np.nan)])
    f = np.cumsum(P.fp, 0); f28 = np.vstack([f[27:-1] - np.vstack([np.zeros((1, f.shape[1])), f[:-29]]), np.full((28, f.shape[1]), np.nan)])
    for nm, A in (("calm", L), ("wild", K)):
        a, ff = [pd.Series(np.nansum(np.where(A > 0, A * z, 0), 1), P.idx)[A.sum(1) > 0][:-28] for z in (r28, f28)]
        lg = pd.Series(np.nansum(np.where(A > 0, A * np.log1p(r28), 0), 1), P.idx)[A.sum(1) > 0][:-28]
        md = pd.Series([np.nanmedian(r28[t][A[t] > 0]) if A[t].any() else np.nan for t in range(len(A))], P.idx).dropna()
        print(top, nm, "28d simple", (a.groupby(a.index.year).mean() * 100).round(1).to_dict(), "fund", (ff.groupby(ff.index.year).mean() * 100).round(1).to_dict())
        print("      log", (lg.groupby(lg.index.year).mean() * 100).round(1).to_dict(), "median coin", (md.groupby(md.index.year).mean() * 100).round(1).to_dict())
