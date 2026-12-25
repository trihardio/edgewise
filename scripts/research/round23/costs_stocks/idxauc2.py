"""Closing price of an Indonesian stock against the last trade before the pre-closing auction (minute bars, November 2021 to January 2023: trading stopped at 14:50, auction to 15:00, then trades at the closing price to 15:15)."""
from ix import *
K = ME.parents[3] / "data/cache/kaggle_ihsg/minutes"; W1, W3 = W("vote"), W("three"); want = np.vstack([np.zeros((1, N), bool), ((W1 > 0) | (W3 > 0))[:-1]]); tick = lambda p: np.select([p < 200, p < 500, p < 2000, p < 5000], [1, 2, 5, 10], 25); o = []
for j in np.flatnonzero(want[(yr >= 2021) & (yr <= 2023)].any(0)):
    p = K / f"{str(names[j])[:4]}.csv"
    if not p.exists(): continue
    x = pd.read_csv(p, usecols=[0, 4, 5], names=["t", "close", "volume"], header=0); x = x[(x.volume > 0) & (x.close > 0)]; x["t"] = pd.to_datetime(x.t.str[:16]); x["mi"] = x.t.dt.hour * 60 + x.t.dt.minute; x["d"] = x.t.dt.normalize(); x["v"] = x.close * x.volume
    a = x[x.mi >= 893].groupby("d").agg(pc=("close", "last"), first=("mi", "min"), va=("v", "sum")); b = x[(x.mi >= 800) & (x.mi < 890)].groupby("d").agg(p0=("close", "last"), m0=("mi", "max")); y = a.join(b, how="inner"); y["day"] = x.groupby("d").v.sum(); y["j"] = j; o.append(y.reset_index())
y = pd.concat(o); y["i"] = days.get_indexer(y.d); y = y[(y.i >= 0) & (y.m0 >= 870)]; y["w"] = want[y.i, y.j]; y["dt"] = (y.pc - y.p0) / tick(y.p0.to_numpy())
for nm_, u in (("all", y), ("days the books want the stock", y[y.w])): e = u.groupby("d").dt.mean(); print(f"{nm_}: n {len(u)}, days {len(e)}; closing price over the last trade before the auction {u.dt.mean():+.3f} ticks (t {e.mean() / e.std() * len(e) ** .5:+.1f}), same {np.mean(u.dt.abs() < .5):.2f}, one tick off {np.mean((u.dt.abs() >= .5) & (u.dt.abs() < 1.5)):.2f}, more {np.mean(u.dt.abs() >= 1.5):.2f}; traded at the closing price Rp {u.va.median():,.0f} (10% of days under {u.va.quantile(.1):,.0f}), {np.median(u.va / u.day):.1%} of the day")
