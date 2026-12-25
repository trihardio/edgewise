"""Weak days, hedged: long ten IDX names picked for weak markets, short EIDO (iShares MSCI Indonesia, New York) for the same dollars, everything in dollars. EIDO of day t-1's New York close is after Jakarta's close of the same date: the short opens at the
New York close of the signal day, before the next Jakarta open. 0.05% a side, 1.5% a year borrow, a margin of half. Picks: ridge of weak.py, dividend payers, low move per rupiah, state-owned, random."""
from weak import *
e = pd.read_parquet(RR.parents[1] / "data/cache/brief/predict_daily.parquet", columns=["EIDO"]).EIDO.dropna(); e.index = pd.DatetimeIndex(e.index).tz_localize(None).normalize(); print("EIDO", e.index[0].date(), e.index[-1].date(), len(e), "flat days by year", (e.pct_change() == 0).groupby(e.index.year).sum().to_dict())
c = e.reindex(e.index.union(s.days)).ffill().reindex(s.days); er = (c / c.shift(1) - 1).fillna(0); h = np.r_[False, weak[:-1]].astype(float); swap = np.abs(np.diff(np.r_[0, h])); idr_ = pd.Series(on(q.IDR["2005":].fillna(0)).to_numpy(), s.days)
short = pd.Series(-h * er.to_numpy() - swap * .0005 - h * .015 / 243, s.days); jk = s.X.pct_change().fillna(0).to_numpy(); print("index on weak days, a year", {int(y): round(100 * float((jk * h)[s.yr == y].sum())) for y in range(2011, 2027)}, "EIDO", {int(y): round(100 * float((er.to_numpy() * h)[s.yr == y].sum())) for y in range(2011, 2027)})
base = [k for k in P if not k.startswith("report")]; A = np.stack([np.nan_to_num(P[k] - .5) for k in base], -1); y = pd.DataFrame(fw).where(pool).to_numpy("float32"); tgt = y - np.nanmean(y, 1, keepdims=True); sc = np.full((T, N), np.nan, "float32")
for yr in range(2013, 2027):
    tr = (s.days < f"{yr}-01-01") & weak; tr[max(0, s.at(f"{yr}-01-01") - 8):] = False; m = tr[:, None] & pool & np.isfinite(tgt); a = A[m]; w = np.linalg.solve(a.T @ a + 300 * np.eye(a.shape[1]), a.T @ (tgt[m] - tgt[m].mean())); u = s.yr == yr; sc[u] = A[u] @ w
rng = np.random.default_rng(3); L = {"ridge": sc, "years with a dividend": P["years with a dividend"], "low move per rupiah": 1 - P["size of a move per rupiah"], "turnover": P["turnover"], "state-owned": P["state-owned"], "random": rng.random((T, N))}; bill = pd.Series(on(q.cash["2005":].fillna(0)).to_numpy(), s.days); R = {}
for n, x in L.items():
    for K in (10, 20):
        b = book(x, K); usd_ = (1 + b) / (1 + idr_) - 1; beta_ = 1.; z = usd_ + short; R[f"{n} {K}"] = z; d = (z - bill)["2013":]; m = d.groupby(d.index.year).sum(); print(f"{n:24s} {K} hedged, over dollar bills {100 * d.mean() * 243:+5.1f} a year Sh {d.mean() / d.std() * 243 ** .5:+.2f} |", " ".join(f"{100 * v:+.0f}" for v in m), flush=True)
pd.DataFrame(R).to_parquet(ME / "data/hedge.parquet")
