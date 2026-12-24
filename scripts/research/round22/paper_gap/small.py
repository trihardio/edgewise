"""Single-coin checks: Unlock Short's ONDO weight, Listing Short's signals, Coin Rotation's gates, from own bars."""
import env, numpy as np, pandas as pd
env.patch()
K = pd.read_parquet(env.HERE / "data/days.parquet"); K["day"] = pd.to_datetime(K.t, unit="ms")
wide = {k: K.pivot(index="day", columns="sym", values=k) for k in ("high", "low", "close", "qv")}
o = {k: v["ONDOUSDT"] for k, v in wide.items()}
v = np.sqrt(((np.log(o["high"] / o["low"]) / 1.665) ** 2).rolling(14).mean()).shift(1)
w = (0.008 / v.clip(lower=.04)).clip(upper=.2).rolling(3).mean()
L = env.ledger("unlock_short")
print("ONDO own weight by held day", w.tail(3).round(4).to_dict(), "ledger", L["positions"]["ONDOUSDT"]["weight"])
print("ONDO closes", o["close"].tail(8).round(4).to_dict())
# hedge basket: 60 most traded coins older than 180 days (30-day mean volume), without BTC and ETH
import lemma.forwardtest.listing_short as ls
live, first = {}, {}
info = env.get("https://fapi.binance.com/fapi/v1/exchangeInfo")["symbols"]; launch = {s["symbol"]: s["onboardDate"] for s in info}
from lemma.forwardtest import flow_book as fb
coins = fb.coins()
q = wide["qv"][coins][lambda d: d.index < pd.Timestamp("2026-12-24")].tail(30)
old = [s for s in coins if 20811 - launch[s] // 86400000 > 180 and s not in ("BTCUSDT", "ETHUSDT")]
top = q[old].mean().where(q[old].notna().sum() >= 20).nlargest(60)
held = {s for s, p in L["positions"].items()}
print("basket: in mine not held", sorted(set(top.index) - held), "held not mine", sorted(held - set(top.index)))
c = wide["close"]["BTCUSDT"]; print("BTC close", c.iloc[-2], "100-day mean", round(c.iloc[:-1].tail(100).mean(), 1))
# listing short: Binance coins 'young' by rule
rule = ls.pick(1798070400); print("listing rule", rule)
for d in (20809, 20810, 20811):
    hits = []
    for s in coins:
        g = K[K.sym == s]
        if d - launch[s] // 86400000 > rule["ages"][1] + 15: continue
        rows = [(int(t // 86400000), a, b, e, f, h) for t, a, b, e, f, h in g[["t", "open", "high", "low", "close", "qv"]].to_numpy()]
        x = ls.signal(rows, d, rule)
        if x: hits.append((s, round(x, 3)))
    print("listing signals on Binance, day", pd.Timestamp(d, unit="D").date(), hits)
