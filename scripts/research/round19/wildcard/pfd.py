"""Preferred-share snapback: the same trade without a NAV. Anchor = the ten preferreds that move most alike (past 250 days, refreshed quarterly).
Signal at close t, fill at close t+1, cost 0.05% + half the estimated spread a side (floor: one cent wide)."""
import cef_up as U; from cef_up import *; import cef_book as K_
f = yh.H / "pfd_panel.pkl"
if not f.exists():
    D = {p.stem: pd.read_parquet(p) for p in sorted((yh.H / "pfd").glob("*.parquet"))}; D = {k: v[v.index >= "2008-01-01"] for k, v in D.items()}; pd.to_pickle({c: pd.DataFrame({k: v[c] for k, v in D.items()}).sort_index() for c in ("close", "adj", "volume", "high", "low", "div")}, f)
D = pd.read_pickle(f); c, a, v = D["close"], D["adj"], D["volume"]; g = c.notna().sum(axis=1) > 5; c, a, v = c[g], a[g], v[g]; ix = c.index
r1 = a.pct_change(fill_method=None).clip(-.3, .3); usd1 = (c * v).rolling(60, min_periods=30).median(); u = (usd1 > 2e5) & (c.rolling(250, min_periods=120).count() >= 120) & (c > 3); H = (np.log(D["high"].loc[ix].clip(lower=.01)) + np.log(D["low"].loc[ix].clip(lower=.01))) / 2; lc = np.log(c)
sp = np.sqrt((4 * (lc - H) * (lc - H.shift(-1))).shift(1).rolling(250, min_periods=120).mean().clip(lower=0)).clip(lower=.01 / c, upper=.03); mk = r1.where(u.shift(1, fill_value=False)).mean(axis=1).fillna(0)
pq = pd.DataFrame(0., ix, c.columns); per = ix.to_period("Q")
for p in per.unique():
    b = np.where(per == p)[0]; s0_ = b[0]
    if s0_ < 250: continue
    w = r1.iloc[s0_ - 250:s0_]; G = w.columns[w.notna().sum() > 120]; k = w[G].sub(mk.iloc[s0_ - 250:s0_], axis=0).rolling(3).sum().corr().to_numpy(copy=True); np.fill_diagonal(k, -9); top = np.argsort(-np.nan_to_num(k, nan=-9), 1)[:, :10]; pq.iloc[b, pq.columns.get_indexer(G)] = np.nanmean(r1.iloc[b][G].fillna(0).to_numpy()[:, top], 2)
e = r1.fillna(0) - pq; cs = e.cumsum(); f_ = {f"d{n}": cs.shift(n) - cs for n in (1, 3, 5, 10, 20, 60)}; yl = D["div"].loc[ix].rolling(252, min_periods=60).sum() / c; f_["yld"] = yl; f_["below_par"] = -np.log(c / 25)
if __name__ == "__main__":
    print("shares", c.shape, "eligible", u.sum(axis=1).groupby(ix.year).mean().round().astype(int).to_dict(), "spread %", (100 * sp.where(u).median(axis=1)).groupby(ix.year).median().round(2).to_dict()); Y = r1.rolling(10).sum().shift(-11).where(u); Y = Y.sub(Y.mean(axis=1), axis=0); fe = []
    for k, x in f_.items(): x = x.where(u); fe += [x.rank(axis=1, pct=True) - .5, x.sub(x.mean(axis=1), axis=0).clip(-.15, .15)]
    X_ = np.stack([np.nan_to_num(x.to_numpy("float32")) for x in fe], 2); y_, uu, S_ = Y.to_numpy(), u.to_numpy(), np.full(c.shape, np.nan)
    for yr in range(2012, 2027):
        z = ix.searchsorted(pd.Timestamp(yr, 1, 1)) - 15; g = np.isfinite(y_[:z]) & uu[:z]; Z = X_[:z][g]; mu, sd = Z.mean(0), Z.std(0) + 1e-9; Z = (Z - mu) / sd; w = np.linalg.solve(Z.T @ Z + .01 * len(Z) * np.eye(Z.shape[1]), Z.T @ y_[:z][g].clip(-.1, .1)); b = ix.year == yr; S_[b] = ((X_[b] - mu) / sd) @ w
    S_ = pd.DataFrame(S_, ix, c.columns); print("top tenth 10-day excess by year %", {k: round(100 * float(x), 2) for k, x in Y.where(S_.where(u).rank(axis=1, pct=True) > .9).stack().groupby(level=0).mean().groupby(lambda t: t.year).mean().items()})
    U.Rr, U.SP, U.idx, U.m, K_.s0 = r1.fillna(0).to_numpy(), sp.fillna(.005).to_numpy(), ix, c.shape[1], ix.searchsorted(pd.Timestamp("2011-12-30")); A_ = r1.where(u.shift(2, fill_value=False)).mean(axis=1).fillna(0)["2012":]; print("average preferred %.2f %.1f%% dd %.0f" % stat(A_), yrs(A_))
    for K in (5, 10, 20):
        for lam in (1., 1.5, 2., 3.): x, tn = book2(S_, K, lam, u=u); x2 = book2(S_, K, lam, 2., u=u)[0]; print(f"K{K} lam{lam} turn {tn:.0f}x sr %.2f cagr %.1f dd %.0f" % stat(x), "| 2x costs %.1f%%" % stat(x2)[1], "| 2020on %.1f%%" % stat(x["2020":])[1], yrs(x) if (K, lam) == (10, 2.) else "")
