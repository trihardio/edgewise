"""Is the quarter's opening special, or did we pick a lucky window? (a) the index itself by decade, years before 2010 never looked at; (b) other countries' indexes; (c) the book with the window started 0 to 57 sessions into the quarter."""
import glob, numpy as np, pandas as pd, panel, lib
j = pd.read_csv(panel.H.parents[1] / "round19/idx52w/data/jkse.csv"); dc = [c for c in j if c.lower() in ("date", "time", "datetime")][0]; j[dc] = pd.to_datetime(j[dc], utc=True).dt.tz_localize(None).dt.normalize(); c = j.drop_duplicates(dc).set_index(dc)[[x for x in j if x.lower() == "close"][0]].astype(float).dropna(); print("JKSE", c.index[0].date(), c.index[-1].date(), len(c))
def turn(c, h=15):
    r = c.pct_change(); q = pd.Series(c.index.to_period("Q"), c.index); n = q.groupby(q).cumcount() + 1; a = r[n <= h].groupby(q[n <= h]).sum() * 100; b = r[n > h].groupby(q[n > h]).mean() * h * 100; return a.iloc[1:], b.reindex(a.index).iloc[1:]
t = lambda s: s.mean() / s.std() * len(s) ** .5
a, b = turn(c); g = (a - b).dropna()
for lo, hi in ((1980, 1999), (2000, 2009), (2010, 2019), (2020, 2026)):
    k = (a.index.year >= lo) & (a.index.year <= hi)
    if k.sum() > 3: print(lo, hi, "quarters", k.sum(), "first 15 sessions %.2f%% (t %.1f, up %.0f%%) | an average 15 sessions of the rest %.2f%% | gap t %.1f" % (a[k].mean(), t(a[k]), (a[k] > 0).mean() * 100, b[k].mean(), t((a - b)[k].dropna())))
print("by quarter start", a.groupby(a.index.quarter).mean().round(2).to_dict()); lib.log("event", "q3 JKSE by decade", "first 15 sessions of a quarter", f"gap t {t(g):.1f}")
