"""Self-check: the account adds up by hand, and signals do not move when later bars are cut off."""
from common import *
import rally as Q, trades_book as T
from edgewise.ta import indicators as ind
e, k = 40000, T.KI["binance:SOLUSDT"]; b = T.KI["binance:BTCUSDT"]
x = Q.hold(pd.DataFrame({"e": [e], "k": [k], "rank": [5.]}), 336); r = T.account(x, 1, -1, 1)
want = -(T.px[k, e + 336] / T.px[k, e] - 1) + (T.btc[e + 336] / T.btc[e] - 1) - 2 * (7e-4 + 7e-4)
fund = sum((T.cf[k, h + 1] - T.cf[k, h]) * T.px[k, h] / T.px[k, e] for h in range(e + 1, e + 337))
assert abs(r.sum() - want - fund) < 2e-4, (r.sum(), want, fund)
c = resample(hourly("binance:SOLUSDT"), "4h")["close"]; n = 6000
f = lambda s: (ind.rsi(s, 14), s / ind.ema(s, 200) - 1)
for a, z in zip(f(c), f(c[:n])): assert np.allclose(a[:n].dropna(), z.dropna())
u = panel.universe(); y = u[(u.exchange == "bybit") & u.use_series & ~u.not_a_coin]; bn = set(u[u.exchange == "binance"].coin)
print("ok | Bybit-only coins whose coin name also exists on Binance:", y[y.coin.isin(bn)].symbol.tolist()[:20])
