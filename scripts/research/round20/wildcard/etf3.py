"""New-ETF fade in calendar time: funds aged 2 to 14 months against seasoned funds and SPY. Dead funds in. Monthly, prices from the SEC fails file."""
from pathlib import Path
import itertools, numpy as np, pandas as pd
D = Path(__file__).parent / "data"; f = pd.read_parquet(D / "etf_ftd.parquet"); f["de"] = f.de.fillna("").str.upper(); de = f.groupby("cusip").de.first()
lev = de.str.contains(r"\b(?:2X|3X|1\.5X|1\.25X|1\.75X|-1X|ULTRA|ULTRAPRO|BULL|BEAR|SHORT|INVERSE|LEVERAGED|DAILY|VIX)\b"); inc = de.str.contains(r"INCOME|YIELD|COVERED|PREMIUM|BOND|TREAS|MUNI|CORP |DURATION|FLOAT|TERM|BUFFER|TARGET|LOAN|CLO|MORTG|AGG|PUT|OPTION|HEDGED EQ")
keep = de.index[~lev & ~inc]; f = f[f.cusip.isin(keep)]; first = f.groupby("cusip").s.min(); last = f.groupby("cusip").s.max(); n = f.groupby("cusip").size()
f["m"] = f.s.dt.to_period("M"); P = f.groupby(["m", "cusip"]).p.last().unstack(); P = P.reindex(pd.period_range(P.index[0], P.index[-1], freq="M")); spy = f.groupby("m").spy.last().reindex(P.index); P = P.ffill(limit=3)
R = P.pct_change(fill_method=None); bad = (R > .6) | (R < -.45); R = R.mask(bad); rs = spy.pct_change(fill_method=None)   # splits and reverse splits look like this in raw prices
fm = first.reindex(P.columns).dt.to_period("M"); lm = last.reindex(P.columns).dt.to_period("M"); mi = np.arange(len(P)); fi = P.index.get_indexer(fm); li = P.index.get_indexer(lm); AGE = mi[:, None] - fi[None, :]; R = R.where(mi[:, None] <= li[None, :]).values
new_ok = (fi >= 6)[None, :] & np.ones_like(AGE, bool); old = (AGE > 36) | ((fi < 3)[None, :] & (AGE > 30)); px = P.values
cnt = f.groupby(["m", "cusip"]).size().unstack().reindex(P.index).fillna(0).rolling(3, min_periods=1).sum().reindex(columns=P.columns).values   # days with fails in the last quarter = how shorted and traded it is
lr = np.log1p(np.nan_to_num(R)); cs = np.vstack([np.zeros(lr.shape[1]), lr.cumsum(0)]); sc = np.concatenate([[0], np.log1p(rs.fillna(0)).cumsum()])
run = lambda k: (cs[1:] - np.vstack([np.zeros((k, lr.shape[1])), cs[1:-k]])) - (sc[1:] - np.concatenate([np.zeros(k), sc[1:-k]]))[:, None]   # last k months against SPY
r6 = run(6); vol = pd.DataFrame(R).rolling(6, min_periods=2).std().values; vol_old = np.nanmedian(np.where(old, vol, np.nan), axis=1)
def port(mask):   # decided at month end t, earned in t+1
    w = np.vstack([np.zeros(mask.shape[1], bool), mask[:-1]]); x = np.where(w & np.isfinite(R), R, np.nan); return pd.Series(np.nanmean(x, 1), P.index), np.isfinite(x).sum(1), w
B = old & (cnt >= 3); ro, no, _ = port(B); rspy = rs.fillna(0)
def stat(y, tag, c=None):
    y = y["2011-01":]; y = y.dropna(); X = np.column_stack([np.ones(len(y)), rspy.reindex(y.index)]); b = np.linalg.lstsq(X, y.values, rcond=None)[0]; e = y.values - X @ b; se = (e.var(ddof=2) * np.linalg.inv(X.T @ X)[0, 0]) ** .5
    print(f"{tag:44s} avg {1200*y.mean():+6.1f}%/yr t {y.mean()/y.std()*len(y)**.5:+.1f} | after SPY beta {b[1]:+.2f}: {1200*b[0]:+6.1f}% t {b[0]/se:+.1f} | " + " ".join(f"{str(k)[2:]}:{100*g.sum():+.0f}" for k, g in y.groupby(y.index.year)) + (f" n~{int(np.median(c))}" if c is not None else ""))
stat(ro - rspy, "seasoned funds minus SPY", no); wins = {}
for (a, b), (rn, rm) in itertools.product(((2, 14), (3, 24), (6, 24), (2, 8)), (("any", None), ("ran up 6m>+5%", (.05, 9)), ("ran up >+15%", (.15, 9)), ("fell <-5%", (-9, -.05)))):
    m = new_ok & (AGE >= a) & (AGE < b) & (cnt >= 3); m = m if rm is None else m & (r6 > rm[0]) & (r6 < rm[1]); rn_, c, w = port(m); wins[(a, b, rn)] = (rn_, w); stat(rn_ - ro, f"new {a}-{b} months, {rn}, minus seasoned", c)
hot = new_ok & (AGE >= 3) & (AGE < 24) & (cnt >= 3) & (vol > 1.5 * vol_old[:, None]); r, c, w = port(hot); stat(r - ro, "new 3-24 months, volatile themes, minus seasoned", c)
h2 = hot & (r6 > .05); r, c, w = port(h2); stat(r - ro, "same, ran up", c); so = old & (cnt >= 3) & (vol > 1.5 * vol_old[:, None]) & (r6 > .05); r2, c2, _ = port(so); stat(r2 - ro, "OLD volatile funds that ran up, minus seasoned", c2)
