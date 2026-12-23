"""Panel prices and funding against the exchanges' own answers today, for the 12 trades that earned most in my book and 12 picked at random."""
import sys

sys.path.insert(0, "scripts/research/round20/review_carry")
import numpy as np
import pandas as pd

import cc
from web import js

ms = lambda d: int(pd.Timestamp(d, tz="UTC").timestamp() * 1000)
T = []
cc.run(cc.prep(7), feas=True, dead="prev", trades=T)
t = pd.DataFrame(T)
t["coin"] = [cc.C[c] for c in t.c]
t = t[(t.p == "bn") & t.s.isin(["gs", "bs"]) & (t.age >= 3)]
n, worst, fbad, seen = 0, 0., 0., []
for h in pd.concat([t.nlargest(12, "pnl"), t.sample(12, random_state=1)]).itertuples():
    a, b, j = cc.IDX[h.d0], min(cc.IDX[h.out], cc.IDX[h.d0] + pd.Timedelta(days=60)), h.c
    k = js(f"https://fapi.binance.com/fapi/v1/klines?symbol={h.coin}USDT&interval=1d&startTime={ms(a.date())}&endTime={ms(b.date())}&limit=100")
    f = js(f"https://fapi.binance.com/fapi/v1/fundingRate?symbol={h.coin}USDT&startTime={ms(a.date()) + 60000}&endTime={ms(b.date()) + 60000}&limit=1000")
    if h.s == "gs":
        s = js(f"https://api.gateio.ws/api/v4/spot/candlesticks?currency_pair={h.coin}_USDT&interval=1d&from={ms(a.date()) // 1000}&to={ms(b.date()) // 1000}")
        s = {int(x[0]) * 1000: float(x[5]) for x in s} if isinstance(s, list) else {}
    else:
        s = js(f"https://api.bybit.com/v5/market/kline?category=spot&symbol={h.coin}USDT&interval=D&start={ms(a.date())}&end={ms(b.date())}&limit=200")
        s = {int(x[0]): float(x[1]) for x in s["result"]["list"]} if isinstance(s, dict) and s.get("result") else {}
    k = {int(x[0]): float(x[1]) for x in k} if isinstance(k, list) else {}
    g = []
    for d in pd.date_range(a, b):
        i, u = cc.IDX.get_loc(d), int(d.timestamp() * 1000)
        for q, v in ((k, cc.P["bn"]["o"][i, j]), (s, cc.S[h.s]["o"][i, j])):
            if u in q and v > 0: g.append(abs(q[u] / v - 1))
    fa = sum(float(x["fundingRate"]) for x in f) if isinstance(f, list) and len(f) < 1000 else np.nan
    i0, i1 = cc.IDX.get_loc(a), cc.IDX.get_loc(b)
    fp = np.nansum(cc.P["bn"]["f"][i0:i1, j])
    seen.append((h.coin, h.s, len(g), round(max(g, default=np.nan) * 1e4, 1), round((fa - fp) * 1e4, 1)))
print("coin, spot venue, prices compared, largest gap in bps, funding gap in bps over the window")
print(seen)
