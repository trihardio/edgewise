import env, numpy as np, pandas as pd
env.patch()
import lemma.forwardtest.listing_short as ls
from lemma.forwardtest import flow_book as fb
K = pd.read_parquet(env.HERE / "data/days.parquet")
info = env.get("https://fapi.binance.com/fapi/v1/exchangeInfo")["symbols"]; launch = {s["symbol"]: s["onboardDate"] // 86400000 for s in info}
rule = ls.pick(1798070400); coins = fb.coins()
for s in sorted(coins, key=lambda s: -launch[s])[:14]:
    g = K[(K.sym == s) & (K.t < 1798070400000)]; a = g[["high", "low", "close", "qv"]].to_numpy()
    if not len(a): print(s, "no bars"); continue
    pl = (a[:, 2] - a[:, 1]) / np.where(a[:, 0] > a[:, 1], a[:, 0] - a[:, 1], np.nan)
    print(s, "age", 20811 - launch[s], "down" if len(a) > 1 and a[-1, 2] < a[-2, 2] else "up", "place", round(np.nanmean(pl[-5:]), 2), "medqv", round(np.median(a[-14:, 3]) / 1e6, 1))
live, first = ls.listed()
rows = []
for s, ms in sorted(live["bybit"].items()):
    if 20811 - ms // 86400000 <= rule["ages"][1] + 15 and first.get(ls.name("bybit", s), 9e15) - ms >= 2 * 86400000:
        r = ls.daily("bybit", s); rows.append((s, 20811 - ms // 86400000, [bool(ls.signal(r, d, rule)) for d in (20809, 20810, 20811)]))
print("bybit-only young", rows)
