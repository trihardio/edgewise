"""Coin Rotation: tokenised US stocks (NVDAB, SOXLB ...) in its list of coins.  What they do to the ranks, the market check and the picks."""
import env, json, urllib.request
import numpy as np, pandas as pd
from lemma.forwardtest import coin_rotation as cr
env.patch()
k = pd.read_parquet(env.CACHE / "coin_rotation/spot_1d.parquet"); today = pd.Timestamp("2026-12-24", tz="UTC")
k = k[k.day >= today - cr.DAYS * cr.DAY]
close, qv = cr.frames(k); base = [c.split("#")[0][:-4] for c in close]
perp = {s["symbol"]: s.get("underlyingType") for s in env.get("https://fapi.binance.com/fapi/v1/exchangeInfo")["symbols"]}
first = pd.read_parquet(env.CACHE / "coin_rotation/spot_1d.parquet").groupby("sym").day.min()
tags = {}
try:
    r = urllib.request.urlopen(urllib.request.Request("https://www.binance.com/bapi/asset/v2/public/asset-service/product/get-products?includeEtf=true", headers={"User-Agent": "paper-research-reader"}), timeout=20)
    tags = {x["b"]: x.get("tags") or [] for x in json.load(r)["data"]}
except Exception as e: print("no tags", type(e).__name__)
tok = [c for c, b in zip(close, base) if "bStocks" in tags.get(b, [])] or [c for c, b in zip(close, base) if b.endswith("B") and (perp.get(b[:-1] + "USDT") not in (None, "COIN"))]
print("stock tokens", len(tok), sorted(t[:-4] for t in tok)[:110])
rank = qv.rolling(30, min_periods=20).median().rank(axis=1, ascending=False)
last = rank.iloc[-1]
for n in (20, 30, 40, 50, 75, 100): print("top", n, "by volume holds", int((last[tok] <= n).sum()), "stock tokens")
for d in close.index[::-30]: print(d.date(), "stock tokens in the top 50 that drive the market check:", int((rank.loc[d][tok] <= 50).sum()))
V, _ = cr.picks(1798070400); V27 = cr.PICKS["rotation"]["2027"]
def gate(c, q):
    r = q.rolling(30, min_periods=20).median().rank(axis=1, ascending=False); b = [s.split("#")[0] for s in c.columns]
    alts = (r.shift(1) <= 50) & ~np.isin(b, ["BTCUSDT", "ETHUSDT"]); a = (1 + (c / c.shift(1) - 1).where(alts).clip(-.9, 3).mean(axis=1).fillna(0)).cumprod()
    return a / a.rolling(50, min_periods=30).mean() - 1
g0, g1 = gate(close, qv), gate(close.drop(columns=tok), qv.drop(columns=tok))
print("alt index over its 50-day mean, last 8 days: with", (100 * g0.tail(8)).round(1).tolist(), "| coins only", (100 * g1.tail(8)).round(1).tolist())
x = pd.concat([g0, g1], axis=1).dropna().tail(75); print("days the two disagree, last 75:", int(((x[0] > 0) != (x[1] > 0)).sum()), "| open with", int((x[0] > 0).sum()), "coins only", int((x[1] > 0).sum()))
print("2026 versions by gate", pd.Series([v["gate"] for v in V]).value_counts().to_dict(), "2027", pd.Series([v["gate"] for v in V27]).value_counts().to_dict(), "U", sorted({v["U"] for v in V}), "K", sorted({v["K"] for v in V}))
for name, vs in (("2026", V), ("2027", V27)):
    vv = [v | {"gate": "none"} for v in vs]
    for lab, c, q in (("as it is", close, qv), ("coins only", close.drop(columns=tok), qv.drop(columns=tok))):
        w = cr.rotation(c, q, vv).iloc[-1]; w = w[w > 1e-6].sort_values(ascending=False)
        print(name, lab, "if the market check opened today: share in stock tokens", round(float(w.reindex(tok).fillna(0).sum() / w.sum()), 3), {s[:-4]: round(float(x), 3) for s, x in w.head(8).items()})
