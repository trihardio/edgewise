"""On top of the wide equal-risk account: shorting the market left in it, weights renewed each quarter, pausing books that lose. 2x costs."""
from lib import *
C = H.parents[3] / "data/cache"; a = pd.read_parquet(C / "us_engine/history.parquet"); a = a.set_index(a.columns[-1]) if "__index_level_0__" in a else a; b = pd.read_parquet(C / "brief/predict_daily.parquet"); print(list(b.columns)); print(a.columns.tolist(), a.index[-1], b.index[-1])
def cal(s): s = s.dropna(); s.index = pd.DatetimeIndex(s.index).tz_localize(None).normalize().as_unit("ns"); s = s[~s.index.duplicated()]; return s.reindex(R2.index).ffill().pct_change().fillna(0)
F = pd.DataFrame(dict(btc=cal(a["BTC-USD"]), spy=cal(a["SPY"]), eido=cal(b["EIDO"]), jk=cal(b["^JKSE"]))); F.to_parquet(H / "data/F.parquet")
print("EIDO a year from 2022", round(100 * F.eido["2022":].mean() * 365, 1), "yearly", (100 * ((1 + F.eido["2019":]).groupby(F.eido["2019":].index.year).prod() - 1)).round(0).to_dict())
base, W = go(REAL, "erc", top=45); rows = {"base": green(base)}; past = {y: (R2.loc[:, w.index].fillna(0) @ w) for y, w in W.items()}
def beta(x, f, n): z = x.rolling(5).sum(); g = f.rolling(5).sum(); return (z.rolling(n).cov(g) / g.rolling(n).var())
from numpy.linalg import lstsq
k = base.index; z = base.rolling(5).sum().iloc[4::5]; g = F.reindex(k).rolling(5).sum().iloc[4::5]; A = np.column_stack([np.ones(len(g)), g[["btc", "spy", "eido"]]]); B = lstsq(A, z, rcond=None)[0]; e = z - A @ B; print("betas of the account (5 days) btc spy eido", B[1:].round(3), "share of swings from them", round(1 - e.var() / z.var(), 3))
cost = dict(btc=.0007, spy=.0005, eido=.001); carry = dict(btc=0, spy=.003 / 365, eido=.03 / 365)                    # a side; borrow a year. EIDO's dividend: see below
for n in (120, 250, 500):
    for hs in (("btc",), ("spy",), ("eido",), ("btc", "spy", "eido")):
        x = base.copy()
        for h in hs:
            bt = pd.concat([beta(past[y], F[h], n).shift(1)[str(y)] for y in W]).reindex(k).clip(-.5, .5).fillna(0)
            wk = pd.Series(np.arange(len(k)) // 7, k); bt = bt.groupby(wk).transform("first"); x = x - bt * F[h].reindex(k) - bt.diff().abs().fillna(0) * cost[h] - bt.clip(lower=0) * carry[h]
        rows[f"short {'+'.join(hs)} {n}d"] = green(x)
# renew weights every quarter, or pause a book whose last n months lost money
for q in (1, 3):
    dates = pd.date_range("2022-01-01", "2026-12-01", freq=f"{q}MS"); parts = []
    for d, nx in zip(dates, list(dates[1:]) + [END + pd.Timedelta(days=1)]):
        Z = R2.copy(); Z = Z.loc[:d - pd.Timedelta(days=1)]; h = Z; y = 2100; ns, ex, _ = menu(h, y, REAL, 45); w = weights(h, y, ns, ex, "erc"); parts.append(R2.loc[d:nx - pd.Timedelta(days=1), w.index].fillna(0) @ w)
    rows[f"weights every {q} months"] = green(pd.concat(parts))
for n in (91, 182, 365):
    for lvl in (0,):
        parts = []; tr = R2.rolling(n, min_periods=60).sum().shift(1)
        for y, w in W.items():
            X = R2.loc[f"{y}-01-01":min(pd.Timestamp(f"{y}-12-31"), END), w.index].fillna(0); on = (tr.loc[X.index, w.index] > lvl).astype(float); on = on.groupby([X.index.year, X.index.month]).transform("first"); parts.append((X * on) @ w)
        rows[f"pause losers of {n} days"] = green(pd.concat(parts))
t = pd.DataFrame(rows).T; t.to_csv(H / "data/e3.csv", float_format="%.3f"); print(t[["yr", "sr", "vol", "dd", "day", "bills", "week", "month", "wd", "ww", "rd", "rw", "rm"]].round(2).to_string())
