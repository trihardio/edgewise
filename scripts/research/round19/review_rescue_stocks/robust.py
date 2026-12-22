"""Thresholds, concentration, market exposure, January switching, cut-data check. Spliced panel, January picks from the base run."""
from book import *; from stress import fixed
D = load("splice"); days = pd.DatetimeIndex(D["days"]); R = pd.read_parquet(ME / "data/grid_splice.parquet"); x, P = chain(R); F = features(D); T, N = D["C"].shape; t1 = days.searchsorted(pd.Timestamp("2003-01-01"))
key = lambda c: (c.split("|")[0], *map(int, c.split("|")[1:]))
# cut data: candidates and ranks at three dates
for d in ("2012-05-15", "2019-02-13", "2025-08-12"):
    t = days.searchsorted(pd.Timestamp(d)); G = features({k: (v[:t + 1] if k != "names" else v) for k, v in D.items()}); print("cut", d, "same ranks", all(np.array_equal(np.nan_to_num(G[q][t], nan=-9), np.nan_to_num(F[q][t], nan=-9)) for q in ("mom", "calm", "sum")), int(G["cand"][t].sum()))
# market
ix = pd.Series(D["ix"], days).pct_change()[x.index].fillna(0); C = D["C"]; r = np.zeros_like(C); r[1:] = C[1:] / C[:-1] - 1; liq = (F["V20"] >= 1e9) & (D["RC"] >= 60); lq = np.vstack([liq[:1], liq[:-1]]); ew = pd.Series(np.nanmean(np.where(lq, r, np.nan), 1), days)[x.index]
A = np.column_stack([np.ones(len(x)), ix, ew]); b, *_ = np.linalg.lstsq(A, x.to_numpy(), rcond=None); e = x - A @ b; print("alpha a year %", round(b[0] * 252 * 100, 1), "beta IHSG, EW", b[1:].round(2), "t", round(b[0] / (e.std() / len(x) ** .5), 1)); stats(ix, "IHSG"); stats(ew, "equal weight, no costs"); print("Sharpe net of 5.7% cash", round((x.mean() - .057 / 252) / x.std() * 252 ** .5, 2))
# January switching: value-weighted turnover between the two sets of versions' last holdings is unknown to the chain; charge a full switch
sw = sum(len(set(P[y]) - set(P.get(y - 1, P[y]))) / 5 for y in P); print("versions replaced each January, sum over years", sw)
y = x.copy(); 
for yr in P:
    if yr - 1 in P: y.loc[y.index[y.index.year == yr][0]] -= .67 * .022 * len(set(P[yr]) - set(P[yr - 1])) / 5
stats(y, "January switches charged 2.2%")
# concentration
al = np.zeros(N); 
for ver in {v for p in P.values() for v in p}:
    yrs = {yy for yy in P if ver in P[yy]}; tr = run(D, F, key(ver), t1)[2]
    for i, a, b_, rr, pnl in tr:
        if days[int(b_)].year in yrs: al[int(i)] += rr
top = np.argsort(-al)[:10]; print("best ten", [str(D["names"][i]) for i in top]); G = dict(F)
for q in ("mom", "calm", "sum"): G[q] = F[q].copy(); G[q][:, top] = np.nan
stats(fixed(D, G, P), "without best ten stocks"); del G
D2 = dict(D); D2["O"] = np.where(D["tr"], D["C"], D["O"]); stats(fixed(D2, F, P), "entry and exit at next close"); del D2
osrc = {}
for nm, kw in {"up 0%": dict(up=0.), "up 10%": dict(up=.1), "up 50%": dict(up=.5), "up 100%": dict(up=1.), "breadth off": dict(breadth=0), "breadth 40%": dict(breadth=.4), "breadth 60%": dict(breadth=.6), "floor Rp 2 bn": dict(floor=2e9), "price Rp 100+": dict(price=100), "price Rp 200+": dict(price=200)}.items():
    G = features(D, **kw); stats(fixed(D, G, P), nm); del G
