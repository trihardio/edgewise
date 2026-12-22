"""Preferred snapback with the dead names put back in."""
import sys; import numpy as np, pandas as pd, yh
import cef_up as U; from cef_up import *; import cef_book as K_
D = pd.read_pickle(yh.H / "pfd_panel.pkl"); g = D["close"].notna().sum(axis=1) > 5; c, a, v = (D[k][g] for k in ("close", "adj", "volume")); ix = c.index; Q = pd.read_pickle(yh.H / "pfd_dead.pkl").reindex(ix)
alive_ = Q.bfill().notna() & Q.ffill().notna(); obs = Q.notna().rolling(250, min_periods=60).mean(); Qf = Q.ffill().where(alive_); fresh = Q.notna().rolling(3, min_periods=1).max() > 0
usd1 = (c * v).rolling(60, min_periods=30).median(); u1 = (usd1 > 2e5) & (c.rolling(250, min_periods=120).count() >= 120) & (c > 3); u2 = (obs > .4) & fresh & (Qf > 3); r1 = a.pct_change(fill_method=None).clip(-.6, .6); r2 = Qf.pct_change(fill_method=None).clip(-.95, .6).fillna(0).where(alive_)
end = Q.apply(lambda s: s.last_valid_index()); 
for s, t in end.items():
    j = ix.get_loc(t)
    if t < ix[-30] and j + 1 < len(ix): p = Q.at[t, s]; r2.iloc[j + 1, r2.columns.get_loc(s)] = -.5 if p < 15 else min(0., 25 / p - 1)      # gone cheap: lose half of what is left; gone near par: called at 25
if "live" not in sys.argv: c, r1, u = pd.concat([c, Qf], axis=1), pd.concat([r1, r2], axis=1), pd.concat([u1, u2], axis=1).fillna(False).astype(bool)
else: u = u1
H = (np.log(D["high"].loc[ix].clip(lower=.01)) + np.log(D["low"].loc[ix].clip(lower=.01))) / 2; lc = np.log(D["close"].loc[ix]); sp = np.sqrt((4 * (lc - H) * (lc - H.shift(-1))).shift(1).rolling(250, min_periods=120).mean().clip(lower=0)).clip(lower=.01 / np.exp(lc), upper=.03).reindex(columns=c.columns).fillna(.005)
mk = r1.where(u.shift(1, fill_value=False)).mean(axis=1).fillna(0); pq = pd.DataFrame(0., ix, c.columns); per = ix.to_period("Q")
for p in per.unique():
    b = np.where(per == p)[0]; s0_ = b[0]
    if s0_ < 250: continue
    w = r1.iloc[s0_ - 250:s0_]; G = w.columns[(w.notna().sum() > 120) & u.iloc[s0_ - 60:s0_].any()]; k = w[G].sub(mk.iloc[s0_ - 250:s0_], axis=0).rolling(3).sum().corr().to_numpy(copy=True); np.fill_diagonal(k, -9); top = np.argsort(-np.nan_to_num(k, nan=-9), 1)[:, :10]; pq.iloc[b, pq.columns.get_indexer(G)] = np.nanmean(r1.iloc[b][G].fillna(0).to_numpy()[:, top], 2)
cs = (r1.fillna(0) - pq).cumsum(); f_ = {f"d{n}": cs.shift(n) - cs for n in (1, 3, 5, 10, 20, 60)}; f_["below_par"] = -np.log(c / 25); f_["d250"] = cs.shift(250) - cs
if __name__ == "__main__":
    print("eligible", u.sum(axis=1).groupby(ix.year).mean().round().astype(int).to_dict()); Y = r1.rolling(10).sum().shift(-11).where(u); Y = Y.sub(Y.mean(axis=1), axis=0); fe = []
    for k, x in f_.items(): x = x.where(u); fe += [x.rank(axis=1, pct=True) - .5, x.sub(x.mean(axis=1), axis=0).clip(-.15, .15)]
    X_ = np.stack([np.nan_to_num(x.to_numpy("float32")) for x in fe], 2); y_, uu, S_ = Y.to_numpy(), u.to_numpy(), np.full(c.shape, np.nan)
    for yr in range(2012, 2027):
        z = ix.searchsorted(pd.Timestamp(yr, 1, 1)) - 15; g = np.isfinite(y_[:z]) & uu[:z]; Z = X_[:z][g]; mu, sd = Z.mean(0), Z.std(0) + 1e-9; Z = (Z - mu) / sd; w = np.linalg.solve(Z.T @ Z + .01 * len(Z) * np.eye(Z.shape[1]), Z.T @ y_[:z][g].clip(-.1, .1)); b = ix.year == yr; S_[b] = ((X_[b] - mu) / sd) @ w
    S_ = pd.DataFrame(S_, ix, c.columns); print("top tenth 10-day excess %", {k: round(100 * float(x), 2) for k, x in Y.where(S_.where(u).rank(axis=1, pct=True) > .9).stack().groupby(level=0).mean().groupby(lambda t: t.year).mean().items()})
    U.Rr, U.SP, U.idx, U.m, K_.s0 = r1.fillna(0).to_numpy(), sp.to_numpy(), ix, c.shape[1], ix.searchsorted(pd.Timestamp("2011-12-30")); A_ = r1.where(u.shift(2, fill_value=False)).mean(axis=1).fillna(0)["2012":]; print("average preferred %.2f %.1f%% dd %.0f" % stat(A_), yrs(A_))
    for K in (5, 10, 20):
        for lam in (1.5, 2., 3.): x, tn = book2(S_, K, lam, u=u); x2 = book2(S_, K, lam, 2., u=u)[0]; print(f"K{K} lam{lam} turn {tn:.0f}x sr %.2f cagr %.1f dd %.0f" % stat(x), "| 2x costs %.1f%%" % stat(x2)[1], yrs(x) if lam == 2. else "")
