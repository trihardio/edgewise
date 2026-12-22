"""Luck checks, notional leverage, small-account test and sleeve mix for the frozen book."""
import numpy as np, pandas as pd, lib as L, roll, warnings; warnings.filterwarnings("ignore")
m, p = L.load(ext=True); b = L.Book(m, p); q = pd.read_parquet(L.D / "pos_main.parquet"); S = pd.read_parquet(L.D / "S_main.parquet"); y = S.MAIN
lev = L.lever(y); z = (y * lev)["2000":]; h = q.shift(2).fillna(0).mul(lev, axis=0)
N = h * (b.px.abs() / b.vol.shift(1)); g = N.abs().sum(axis=1)["2000":]
print("10% vol book: gross notional mean/median/max", g.mean().round(1), g.median().round(1), g.max().round(1)); print(" by class", N.abs().T.groupby(m.cls).sum().T["2000":].mean().round(2).to_dict())
one = ["SOFR", "EURIBOR", "FED", "US2", "US3", "SHATZ", "KR3", "BTP3"]; print(" without 1-3 year rates", N.drop(columns=[c for c in one if c in N]).abs().sum(axis=1)["2000":].mean().round(1))
print("held", (h != 0).sum(axis=1)["2000":].mean().round(0), "| one-way turnover x notional a year", (N.diff().abs().sum(axis=1)["2000":].mean() * 252 / g.mean()).round(1), "| cost %/yr", round(100 * 252 * ((S["MAIN gross"] - y) * lev)["2000":].mean(), 2))
for nm, s in (("10%", 1), ("20%", 2), ("30%", 3)):
    x = z * s; e = (1 + x).cumprod(); r = np.random.default_rng(1); v = x.to_numpy(); n = len(v); half = 0; B = 1000
    for _ in range(B):                                    # 5-year paths from 60-day blocks
        s0 = r.integers(0, n - 60, 21); w = np.concatenate([v[i:i + 60] for i in s0]); half += np.cumprod(1 + w).min() < .5
    print(nm, "vol:", L.stat(x), "chance of being down half within 5 years", half / B)
one_x = z / g.shift(0).clip(lower=1e-9).reindex(z.index); print("gross fixed at 1x:", L.stat(one_x), "| gross capped at 1x with the 10% target is the same series, gross never fell below", g.min().round(2))
yr = lambda x: (100 * ((1 + x).groupby(x.index.year).prod() - 1)).round(1)
a = yr(z); print("years up", (a > 0).sum(), "of", len(a), "| without best year", a.idxmax(), L.stat(z[z.index.year != a.idxmax()]), "| 2016-26", L.stat(z["2016":]))
# luck: the same positions shifted in time by a random 1 to 15 years, per market block (same shift for all, keeps exposure and turnover)
rng = np.random.default_rng(7); Q = q["1995":]; Z = b.z["1995":]; V = Q.to_numpy(); zz = Z.to_numpy(); act = np.isfinite(b.px["1995":].to_numpy()); R = []
for _ in range(300):
    k = rng.integers(252, len(V) - 252); w = np.roll(V, k, axis=0) * act; R.append(L.sr(pd.Series(np.nansum(np.roll(w, 2, axis=0) * zz, axis=1), Z.index)["2000":]))
print("gross Sharpe real", round(L.sr(S["MAIN gross"]["2000":]), 2), "shifted signals median/95th/max", np.percentile(R, [50, 95, 100]).round(2))
flip = [L.sr(((h * b.z)["2000":] * rng.choice([-1, 1], h.shape[1])).sum(axis=1)) for _ in range(300)]; print("random sign per market 95th/max", np.percentile(flip, [95, 100]).round(2))
sp = pd.read_parquet(L.D / "etf.parquet")["Adj Close|SPY"].pct_change(); rt = pd.read_parquet(L.D / "x_rates.parquet").DTB3; sx = (sp - rt.reindex(sp.index.union(rt.index)).ffill().shift(1).reindex(sp.index) / 25200)["2000":]
print("SPY over bills 2000-26 Sharpe", round(L.sr(sx), 2), "at 10% vol", L.stat(sx * .10 / (sx.std() * L.ANN)), "| corr", z.corr(sx).round(2), "| in SPY down years", {k: v for k, v in a.items() if k in (2000, 2001, 2002, 2008, 2018, 2022)})
c = (h * b.z)["2000":]; pc = c.T.groupby(m.cls).sum().T; print("gross pnl %/yr by class", (25200 * pc.mean()).round(1).to_dict(), "| 2016+", (25200 * pc["2016":].mean()).round(1).to_dict())
top = (25200 * c.mean()).sort_values(); print("best", top.tail(6).round(2).to_dict(), "worst", top.head(5).round(2).to_dict())
z.rename("ret").to_csv(L.D / "main10.csv"); one_x.rename("ret").to_csv(L.D / "main1x.csv"); print("gross 1x yearly", yr(one_x).to_dict())
