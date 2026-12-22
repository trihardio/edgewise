"""First map of the stock perps: hour-of-day drift, weekends, and daily cross-section signals (the live crypto Flow Book rule unchanged is one of them)."""
from tf import *
P = hourly(); r = np.log(P["o"].shift(-1) / P["o"]); liq = P["qv"].rolling(24 * 14, min_periods=72).mean() * 24
ok = liq.shift(1) > 1e6; e = r.where(ok).mean(axis=1); wk = e.index.dayofweek < 5
print("names", P["o"].shape, "median daily volume $M", round(P["qv"].tail(720).sum().median() / 30e6, 2), "over $5M:", int((P["qv"].tail(720).sum() / 30 > 5e6).sum()))
h = e[wk].groupby(e[wk].index.hour).agg(["mean", "std", "count"]); print("bps by hour weekdays:", " ".join(f"{i}:{x * 1e4:.1f}" for i, x in h["mean"].items()))
print("weekend bps an hour", round(e[~wk].mean() * 1e4, 2), "weekday", round(e[wk].mean() * 1e4, 2))
S = {}
for hour in (0, 13, 20):
    d = daily(P, hour); med = d["qv"].rolling(14, min_periods=5).median().shift(1); vol = d["ret"].rolling(20, min_periods=8).std().shift(1); u = (med > 1e6) & (d["o"].notna().cumsum() > 10)
    ts = (d["tq"] / d["qv"]).shift(1); f = d["fund"].shift(1); c = np.log(d["o"])
    X = {"flowbook7/3": ts.rolling(7, min_periods=5).mean().where(u).rank(axis=1, pct=True) - f.rolling(3, min_periods=2).mean().where(u).rank(axis=1, pct=True),
         "taker7": ts.rolling(7, min_periods=5).mean(), "taker1": ts, "-fund1": -f, "-fund3": -f.rolling(3, min_periods=2).mean(), "-fund14": -f.rolling(14, min_periods=8).mean(),
         "rev1": -c.diff(1), "rev3": -c.diff(3), "mom7": c.diff(7), "mom20": c.diff(20), "volsurge": np.log(d["qv"].shift(1) / med)}
    for k, s in X.items():
        for H in (1, 5, 10):
            T = legs(s.where(u), vol).rolling(H, min_periods=1).mean(); g, c0 = book(T, d); g = g["2026-04-15":"2026-12-20"]
            print(f"h{hour:02d} {k:12s} H{H:2d} net {stat(g)} | gross ann {(g + c0).mean() * 365:6.1%} | 2x {(g - c0).mean() * 365:6.1%} | 1st/2nd half {g[:'2026-08-15'].mean() * 365:6.1%} {g['2026-08-16':].mean() * 365:6.1%}")
