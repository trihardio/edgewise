"""Order books of the hourly Bitcoin and Ether high and low markets every ~15 s, with Binance's price -> data/live2_<start>.jsonl. live2.py UNTIL(HH:MM local). Reads public data, places nothing."""
import sys, time, json, datetime as dt
from kal import K, S, D
end = dt.datetime.combine(dt.date.today(), dt.time(*map(int, sys.argv[1].split(":")))).timestamp(); out = open(D / f"live2_{time.strftime('%m%d_%H%M')}.jsonl", "a"); hour, T = None, []
while time.time() < end:
    t0 = time.time()
    try:
        if t0 // 3600 != hour and t0 % 3600 > 20:
            T = [m["ticker"] for s in ("KXBTCMAXH", "KXBTCMINH", "KXETHMAXH", "KXETHMINH") for m in S.get(K + "/markets", params={"series_ticker": s, "status": "open", "limit": 200}, timeout=15).json()["markets"]]; hour = t0 // 3600
        if T:
            r = S.get(K + "/markets/orderbooks", params=[("tickers", x) for x in T[:100]], timeout=15); b = time.time(); p = S.get("https://fapi.binance.com/fapi/v1/ticker/bookTicker", timeout=15).json()
            out.write(json.dumps({"b": round(b, 2), "books": {o["ticker"]: [o["orderbook_fp"]["yes_dollars"][-5:], o["orderbook_fp"]["no_dollars"][-5:]] for o in r.json()["orderbooks"]}, "px": {q["symbol"]: [q["bidPrice"], q["askPrice"]] for q in p if q["symbol"] in ("BTCUSDT", "ETHUSDT")}}) + "\n"); out.flush()
    except Exception as e: print(time.strftime("%H:%M:%S"), type(e).__name__, str(e)[:150], flush=True); time.sleep(5)
    time.sleep(max(0, 15 - (time.time() - t0)))
print("done")
