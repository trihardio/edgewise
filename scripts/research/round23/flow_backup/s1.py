"""Real order books of Binance USDT perps today by 30-day volume rank: half spread and the cost of walking the book for $1,000, $5,000 and $20,000 a side, in bps from the middle price. One slow public request a coin."""
from c import *
import json, time, urllib.parse, urllib.request
def get(u): return json.load(urllib.request.urlopen(urllib.request.Request("https://fapi.binance.com" + u, headers={"User-Agent": "paper-research-reader"}), timeout=20))
info = {s["symbol"] for s in get("/fapi/v1/exchangeInfo")["symbols"] if s["status"] == "TRADING" and s["quoteAsset"] == "USDT" and s["contractType"] == "PERPETUAL" and s.get("underlyingType", "COIN") == "COIN"}
z = np.load(CN / "data/panel.npz"); med = pd.Series(z["med"][-1], [str(c) for c in z["cols"]]); med = med[[c for c in med.index if c in info]].dropna().sort_values(ascending=False); rows = []
for r, (s, v) in enumerate(med.items(), 1):
    if r > 200 or (r <= 100 and r % 5): continue
    b = get(f"/fapi/v1/depth?symbol={urllib.parse.quote(s)}&limit=500"); mid = (float(b["bids"][0][0]) + float(b["asks"][0][0])) / 2; o = dict(rank=r, sym=s, med=v / 1e6, half=1e4 * (float(b["asks"][0][0]) / mid - 1))
    for usd in (1000, 5000, 20000):
        c = []
        for side in ("bids", "asks"):
            left, got = usd, 0.
            for p, q in b[side]:
                p, q = float(p), float(q); t = min(left, p * q); got += t * abs(p / mid - 1); left -= t
                if left <= 0: break
            c.append(1e4 * got / usd if left <= 0 else np.nan)
        o[f"c{usd}"] = np.mean(c)
    rows.append(o); time.sleep(.25)
q = pd.DataFrame(rows); q.to_csv(D / f"depth_{pd.Timestamp.now('UTC'):%Y%m%d_%H%M}.csv", index=False); q["band"] = pd.cut(q["rank"], [0, 50, 100, 150, 200])
print(pd.Timestamp.now("UTC"), len(q)); print("median\n", q.groupby("band", observed=True)[["med", "half", "c1000", "c5000", "c20000"]].median().round(1).to_string(), "\nnine of ten\n", q.groupby("band", observed=True)[["half", "c1000", "c5000", "c20000"]].quantile(.9).round(1).to_string()); print("too thin for 20,000:", q.c20000.isna().sum())
