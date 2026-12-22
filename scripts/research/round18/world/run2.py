"""Families G and H on design data. Calendar trades are known ahead, so they may fill at the close they name."""
import sys
import numpy as np, pandas as pd
import data as D, lib as L
from fomc import fomc

part = "design"
d = L.Data(part)
rows, books = [], {}
def add(name, gross, cost_days, cost_units, expo):
    """gross: daily return; cost_units: sides traded each day; expo: capital at work share"""
    g = gross[L.START:].fillna(0); c = cost_units.reindex(g.index).fillna(0) * L.COST
    y, y2 = g - c, g - 2 * c
    o, e = L.halves(y); s = L.stat(y)
    n = (cost_units[L.START:] > 0).sum()
    ev = g[g != 0]
    rows.append(dict(name=name, sr_odd=o, sr_even=e, **s, sr2x=L.stat(y2)["sr"], sr_gross=L.stat(g)["sr"],
                     bps_day=1e4 * ev.mean(), days=len(ev), expo=expo[L.START:].mean()))
    books[name] = y


f = d.adj / d.cl
on = (d.op * f) / d.adj.shift(1) - 1                 # close to open, dividends included
one = pd.Series(1.0, d.days)
for s in ("SPY", "QQQ"):
    add(f"G overnight {s}", on[s] - d.rf, None, one * 2, one)
pos = pd.Series(range(len(d.days)), d.days)
p = d.days.to_period("M")
fwd = pos.groupby(p).cumcount() + 1
last = pd.Series(np.r_[p[1:] != p[:-1], False], d.days)
tom = ((fwd <= 3) | last).astype(float)
sides = tom.diff().abs().fillna(0)
add("G turn of month SPY", tom * d.x["SPY"], None, sides, tom)
add("G turn of month SPY QQQ IWM EFA", tom * d.x[["SPY", "QQQ", "IWM", "EFA"]].mean(axis=1), None, sides, tom)
rest = (1 - tom) * d.x["SPY"]
print("SPY bps/day in TOM window vs other days:", round(1e4 * d.x["SPY"][L.START:][tom[L.START:] > 0].mean(), 1), round(1e4 * d.x["SPY"][L.START:][tom[L.START:] == 0].mean(), 1))
F = fomc(range(2004, 2018))
print("FOMC days", len(F), "a year", dict(pd.Series(F.year).value_counts().sort_index()))
fd = pd.Series(d.days.isin(F).astype(float), d.days)
add("G FOMC day SPY", fd * d.x["SPY"], None, fd * 2, fd)

EQ = ["SPY", "QQQ", "IWM", "EFA", "EEM", "EWJ"]
ibs = (d.cl[EQ] - d.lo[EQ]) / (d.hi[EQ] - d.lo[EQ]).replace(0, np.nan)
sig = (ibs < .2) & (d.adj[EQ] > d.adj[EQ].rolling(200).mean())
oadj = d.op * f
o2c = d.adj[EQ] / oadj[EQ] - 1
o2o = oadj[EQ].shift(-1) / oadj[EQ] - 1
h1 = sig.shift(1).fillna(False).astype(float)
add("H pullback open to close", (h1 * o2c).mean(axis=1), None, h1.sum(axis=1) * 2 / 6, h1.mean(axis=1))
ex = d.cl[EQ] > d.hi[EQ].shift(1)
st = pd.DataFrame(np.nan, d.days, EQ).mask(ex, 0.0).mask(sig, 1.0).ffill().fillna(0)
held = st.shift(1).fillna(0)                          # filled at the open after the signal close, held open to open
add("H pullback until close above prior high", (held * o2o.sub(d.rf, axis=0)).mean(axis=1), None, held.diff().abs().sum(axis=1).fillna(0) / 6, held.mean(axis=1))
n_tr = int((held.diff() > 0)[L.START:].sum().sum())
print("H2 trades", n_tr, "gross bps a trade", round(1e4 * (held * o2o)[L.START:].sum().sum() / n_tr, 1))
t = pd.DataFrame(rows)
t.to_csv(L.HERE / "versions_gh.csv", index=False)
pd.DataFrame(books).to_parquet(L.HERE / "cache/books_gh.parquet")
print(t.round(2).to_string(index=False))
