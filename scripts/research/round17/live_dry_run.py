"""Dry run of the live module on real Binance data: today's target book, no ledger written. Then December's days, which
no backtest in this repo has read: the same function on the same fetched bars, marked open to open."""
import time

import pandas as pd

from edgewise.forwardtest import flow_book as fb

t0, keep = time.time(), {}
orig = fb.weights
fb.weights = lambda *a: keep.setdefault("w", orig(*(keep.setdefault("a", a))))
w = fb.target(time.time())
print(f"{time.time()-t0:.0f}s, {len(keep['a'][0].columns)} coins, last closed day {keep['a'][0].index[-1].date()}, names {len(w)}, gross {w.abs().sum():.2f}, net {w.sum():+.3f}")
f = lambda s: ", ".join(f"{k[:-4]} {v*100:+.1f}%" for k, v in s.items())  # noqa: E731
print("longs: ", f(w.sort_values(ascending=False).head(8)))
print("shorts:", f(w.sort_values().head(8)))
close, _, _, fund = keep["a"]
W = keep["w"].shift(1)
r = close.pct_change(fill_method=None).fillna(0)
cost = (W.diff().abs() * pd.Series({c: fb.side_cost(c) for c in W})).sum(axis=1)
x = ((W * r).sum(axis=1) - (W * fund.fillna(0)).sum(axis=1) - cost)["2026-12-01":]
btc = r["BTCUSDT"]["2026-12-01":]
print(f"December 1-{x.index[-1].day}: book {x.sum()*100:+.2f}% after costs, days up {(x>0).sum()}/{len(x)}, BTC {btc.sum()*100:+.1f}%, average coin {r['2026-12-01':].mean(axis=1).sum()*100:+.1f}%")
