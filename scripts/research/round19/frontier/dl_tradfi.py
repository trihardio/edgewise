"""Binance perps on stocks, indices, metals and FX (round the clock): hourly bars with taker flow, and funding, whole life. Delisted ones the API still serves are kept."""
import json, sys, time, urllib.request, pandas as pd, pathlib
D = pathlib.Path(__file__).parent / "data/tradfi"; D.mkdir(parents=True, exist_ok=True); B = "https://fapi.binance.com/fapi/v1/"
def g(u):
    for k in range(6):
        try:
            with urllib.request.urlopen(B + u, timeout=30) as r:
                if int(r.headers.get("X-MBX-USED-WEIGHT-1M", 0)) > 1400: time.sleep(15)
                return json.loads(r.read())
        except Exception as e:
            print(u[:60], str(e)[:80], flush=True)
            if "418" in str(e): sys.exit("banned")
            time.sleep(20 * (k + 1))
info = [s for s in g("exchangeInfo")["symbols"] if s["contractType"] == "TRADIFI_PERPETUAL"]
json.dump([{k: s.get(k) for k in ("symbol", "underlyingType", "underlyingSubType", "status", "onboardDate", "quoteAsset")} for s in info], open(D / "meta.json", "w"))
for s in info:
    y = s["symbol"]; f = D / f"{y}.parquet"
    if f.exists() or s["quoteAsset"] != "USDT": continue
    rows, t = [], s["onboardDate"]
    while True:
        k = g(f"klines?symbol={y}&interval=1h&startTime={t}&limit=1500") or []; rows += k
        if len(k) < 1500: break
        t = k[-1][0] + 1
    if not rows: continue
    d = pd.DataFrame([[r[0], *map(float, (r[1], r[2], r[3], r[4], r[7], r[10])), int(r[8])] for r in rows], columns=["t", "o", "h", "l", "c", "qv", "tq", "n"]); d.index = pd.to_datetime(d.pop("t"), unit="ms", utc=True)
    fu, t = [], s["onboardDate"]
    while True:
        q = g(f"fundingRate?symbol={y}&startTime={t}&limit=1000") or []; fu += q
        if len(q) < 1000: break
        t = q[-1]["fundingTime"] + 1
    d["fund"] = pd.Series([float(x["fundingRate"]) for x in fu], index=pd.to_datetime([x["fundingTime"] for x in fu], unit="ms", utc=True).floor("h")).groupby(level=0).sum() if fu else 0.
    d.astype("float32").to_parquet(f)
print("done", len(info), len(list(D.glob("*.parquet"))), flush=True)
