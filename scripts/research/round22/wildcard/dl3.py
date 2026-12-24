"""Stock perps on other venues, public market data, one request at a time: MEXC hourly since July 2025, Hyperliquid builder perps 4-hour bars for their whole life."""
import json, time, urllib.request, urllib.error, pandas as pd
from pathlib import Path
D = Path(__file__).parent / "data"; UA = {"User-Agent": "paper-research-reader", "Content-Type": "application/json"}
def req(u, body=None, n=5):
    for i in range(n):
        try: return json.loads(urllib.request.urlopen(urllib.request.Request(u, headers=UA, data=json.dumps(body).encode() if body else None), timeout=40).read())
        except (urllib.error.URLError, OSError, ValueError): time.sleep(4 * 2 ** i)
def mexc():
    O = D / "mexc"; O.mkdir(exist_ok=True); m = [(x["symbol"], x.get("createTime", 0)) for x in req("https://contract.mexc.com/api/v1/contract/detail")["data"] if "STOCK_USDT" in x["symbol"]]; json.dump(m, open(D / "mexc_meta.json", "w")); print("mexc names", len(m), flush=True)
    for s, c in sorted(m, key=lambda x: x[1]):
        f = O / f"{s.replace('STOCK_USDT', '')}.parquet"
        if f.exists() or c > 1788000000000: continue
        t, r = max(int(c / 1000) - 3600, 1751328000), []
        while t < 1798100000:
            x = (req(f"https://contract.mexc.com/api/v1/contract/kline/{s}?interval=Min60&start={t}&end={t + 1999 * 3600}") or {}).get("data") or {}; time.sleep(.25)
            if x.get("time"): r.append(pd.DataFrame({k: x[k] for k in ("time", "open", "high", "low", "close", "vol", "amount")}))
            t += 2000 * 3600
        if r: pd.concat(r).drop_duplicates("time").to_parquet(f)
    print("mexc files", len(list(O.glob("*.parquet"))), flush=True)
def hl():
    O = D / "hl4"; O.mkdir(exist_ok=True); P = "https://api.hyperliquid.xyz/info"; dx = [x["name"] for x in req(P, {"type": "perpDexs"})[1:]]; todo = []
    for d in dx:
        a = req(P, {"type": "metaAndAssetCtxs", "dex": d}); time.sleep(.5)
        if a: todo += [(float(c["dayNtlVlm"]), u["name"], bool(u.get("isDelisted"))) for u, c in zip(a[0]["universe"], a[1])]
    json.dump(todo, open(D / "hl_meta.json", "w")); print("hl", len(dx), "venues", len(todo), "contracts", flush=True)
    for v, n, dead in sorted(todo, reverse=True)[:220]:
        f = O / (n.replace(":", "_") + ".parquet")
        if f.exists(): continue
        x = req(P, {"type": "candleSnapshot", "req": {"coin": n, "interval": "4h", "startTime": 1690000000000, "endTime": 1798100000000}}); time.sleep(.6)
        if x: pd.DataFrame([[q["t"], q["o"], q["h"], q["l"], q["c"], q["v"]] for q in x], columns="t o h l c v".split()).astype(float).to_parquet(f)
    print("hl files", len(list(O.glob("*.parquet"))), flush=True)
mexc(); hl()
