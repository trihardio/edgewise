"""Bitcoin's four-year cycle: stay out for some months after each halving's boom. The window comes from earlier cycles only."""
import numpy as np
import pandas as pd
from eng import ME, stats

H = pd.to_datetime(["2012-11-28", "2016-07-09", "2020-05-11", "2024-04-20", "2028-04-15"])
c = pd.read_parquet(ME.parents[1] / "round20/onchain/data/cm/btc.parquet")
s = c.set_index(pd.to_datetime(c.day)).PriceUSD.astype(float).sort_index()
s = s[~s.index.duplicated()].dropna()
s.index = pd.DatetimeIndex(s.index).tz_localize(None)
r = s.pct_change().loc["2011-06-01":].fillna(0)
r.to_frame("r").to_parquet(ME / "data/btc_long.parquet")
bill = pd.read_parquet(ME / "data/rets.parquet", columns=["cash"]).cash * 252 / 365
bill = bill.reindex(r.index, method="ffill").fillna(0)
m = np.full(len(r), np.nan)                                       # months since the last halving, 0 to 48
for a, b in zip(H[:-1], H[1:]):
    k = (r.index >= a) & (r.index < b)
    m[k] = (r.index[k] - a).days / (b - a).days * 48
m[r.index < H[0]] = (r.index[r.index < H[0]] - H[0]).days / 30.44 + 48
cyc = np.searchsorted(H.values, r.index.values, side="right") - 1    # -1: before the first
print("return by half year after the halving, %, each cycle")
t = pd.DataFrame({"r": np.log1p(r.values), "h": (m // 6 * 6).astype(int), "c": cyc})
print((np.expm1(t.pivot_table(index="h", columns="c", values="r", aggfunc="sum")) * 100).round(0).to_string())


def pos(start, length):
    x = (m >= start) & (m < start + length)
    return 1. - x


def net(p):
    p = np.r_[0, p[:-1]] if len(p) else p                         # the calendar is known: trade the day after
    return p * r.values + (1 - p) * bill.values - np.abs(np.diff(np.r_[0, p])) * .0012


WIN = [(a, l) for a in range(0, 48, 2) for l in (6, 9, 12, 15, 18) if a + l <= 48]
R = {w: net(pos(*w)) for w in WIN}
hold = net(np.ones(len(r)))
print(len(WIN), "windows")
out = np.full(len(r), np.nan)
for i, (a, b) in enumerate(zip(H[1:-1], H[2:]), start=1):
    past = r.index < a
    best = sorted(WIN, key=lambda w: -np.log1p(R[w][past]).sum())
    now = (r.index >= a) & (r.index < b)
    out[now] = np.mean([R[w][now] for w in best[:5]], axis=0)
    gain = lambda x: round((np.prod(1 + x[now]) - 1) * 100)
    others = np.array([gain(R[w]) for w in WIN])
    print(f"cycle from {a.date()}: windows learned before it {best[:5]}; made {gain(out)}%, holding {gain(hold)}%, share of all windows that did worse {np.mean(others < gain(out)):.2f}")
q = ~np.isnan(out)
for n, x in (("cycle", out[q]), ("hold", hold[q])):
    print(n, {k: round(v, 2) for k, v in stats(x, bill.values[q], 365).items()})
y = r.index[q].year
print(pd.DataFrame({"cycle": out[q], "hold": hold[q]}).groupby(y).apply(lambda d: ((1 + d).prod() - 1) * 100).round(0).T.to_string())
pd.DataFrame({"date": r.index[q], "ret": out[q]}).to_csv(ME / "data/btc_cycle.csv", index=False)
