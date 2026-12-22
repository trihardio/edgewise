from rv import *
from scipy import stats as ss
rng = np.random.default_rng(19)
L = lambda k: np.load(S + f"roll_{k}.npy").astype(float)
one = lambda tag, f: print(tag, {k: (float(v) if k != "years" else list(v.values())) for k, v in stats(f.ret if hasattr(f, "ret") else f).items()}, flush=True)
for nm in ("none", "pick", "tv"):
    W = L(nm); b = .002 if nm == "tv" else 0
    f, by = simulate(W, "2022-01-01", band=b, detail=True); one(nm, f)
    one(nm + " fill 1h later", simulate(W, "2022-01-01", band=b, kind="open1"))
    W2 = np.vstack([W[:1] * 0, W[:-1]]); one(nm + " fill 1 day later", simulate(W2, "2022-01-01", band=b))
    one(nm + " 3x cost", simulate(W, "2022-01-01", band=b, cmult=3))
    one(nm + " no funding", simulate(W, "2022-01-01", band=b, fund=False))
    c = pd.Series(by.sum(axis=0), cols).sort_values(); n10 = c.index[-10:]; w10 = c.index[:10]
    print("  best", {k: round(100 * v, 1) for k, v in c.tail(6).items()}, "worst", {k: round(100 * v, 1) for k, v in c.head(6).items()}, "sum", round(100 * c.sum(), 1), "coins traded", int((c != 0).sum()), "coins positive %", round(100 * float((c[c != 0] > 0).mean())))
    m = np.isin(cols, n10); X = W.copy(); X[:, m] = 0; one("  minus 10 best coins", simulate(X, "2022-01-01", band=b))
    m |= np.isin(cols, w10); X = W.copy(); X[:, m] = 0; one("  minus 10 best and 10 worst", simulate(X, "2022-01-01", band=b))
    r = f.ret; one("  minus 10 best days", r.drop(r.nlargest(10).index)); print("  worst days", {str(k.date()): round(100 * v, 1) for k, v in r.nsmallest(4).items()})
    mk = Oret.where(uni(80).shift(1).fillna(False)).mean(axis=1).reindex(r.index).fillna(0); btc = Oret.BTCUSDT.reindex(r.index).fillna(0)
    g = ss.linregress(mk, r); h = ss.linregress(btc, r)
    print("  beta top80", round(g.slope, 3), "alpha/yr %", round(36500 * g.intercept, 1), "t", round(g.intercept / g.intercept_stderr, 1), "| beta btc", round(h.slope, 3), "alpha", round(36500 * h.intercept, 1), "| mean net", round(f.net.mean(), 3))
    q = P["qv"].to_numpy()[-len(f) - 1:-1]; hw = np.abs(W[-len(f) - 1:-1]); dw = np.abs(np.diff(W, axis=0))[-len(f):]
    for eq in (1e4, 1e5, 1e6): print("  equity", int(eq), "share of traded value in coins where order is over 0.5 pct of the day's volume:", round(float((dw * (dw * eq > .005 * np.nan_to_num(q))).sum() / dw.sum()), 3), end="")
    print()
    m = r.groupby(r.index.to_period("M")).apply(lambda x: (1 + x).prod() - 1); print("  months up", round(100 * (m > 0).mean()), "% worst month", round(100 * m.min(), 1))
# book luck: same structure, random scores kept for 14 days
W = {t: uni(t) for t in (40, 80)}; sims = []
for i in range(40):
    z = pd.DataFrame(np.repeat(rng.random((len(idx) // 14 + 1, len(cols))), 14, axis=0)[:len(idx)], idx, cols); w = 0
    for t in (40, 80): w = w + sum(day(z.where(W[t]), .2).rolling(n, min_periods=1).mean() for n in (7, 14)) / 4
    sims.append(stats(simulate(w, "2022-01-01").ret))
s = pd.DataFrame(sims); print("random books n=40: cagr", s.cagr.describe()[["mean", "min", "max"]].round(1).to_dict(), "sharpe", s.sharpe.describe()[["mean", "min", "max"]].round(2).to_dict())
one("round 17 book (frozen before 2024), 2024 on", pd.read_parquet("data/cells.parquet")["0a0.2x"].loc["2024":])
r = pd.read_parquet("data/cells.parquet").loc["2022":]; v = r.mean() / r.std() * 365 ** .5; print("126 cells 2022+: Sharpe min/median/max", v.min().round(2), v.median().round(2), v.max().round(2), "cells losing", int((r.mean() < 0).sum()))
print("buy and hold top 80 daily equal weight at 15% vol", stats(mk * .15 / (mk.std() * 365 ** .5))["cagr"], "BTC", stats(btc * .15 / (btc.std() * 365 ** .5))["cagr"])
