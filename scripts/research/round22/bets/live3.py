"""Order book of the TruEV ladder once a minute with copper beside it -> data/live3_<start>.jsonl. live3.py UNTIL(HH:MM local). Reads public data, places nothing."""
import sys, time, json, datetime as dt
from kal import K, S, D
end = dt.datetime.combine(dt.date.today(), dt.time(*map(int, sys.argv[1].split(":")))).timestamp(); out = open(D / f"live3_{time.strftime('%m%d_%H%M')}.jsonl", "a")
while time.time() < end:
    t0 = time.time()
    try:
        T = [m["ticker"] for m in S.get(K + "/markets", params={"series_ticker": "KXTRUEV", "status": "open", "limit": 200}, timeout=15).json()["markets"]]
        if T:
            r = S.get(K + "/markets/orderbooks", params=[("tickers", x) for x in T[:60]], timeout=15).json(); p = S.get("https://fapi.binance.com/fapi/v1/ticker/bookTicker", params={"symbol": "COPPERUSDT"}, timeout=15).json()
            out.write(json.dumps({"b": round(time.time(), 1), "cu": [p["bidPrice"], p["askPrice"]], "books": {o["ticker"]: [o["orderbook_fp"]["yes_dollars"], o["orderbook_fp"]["no_dollars"]] for o in r["orderbooks"]}}) + "\n"); out.flush()
    except Exception as e: print(time.strftime("%H:%M:%S"), type(e).__name__, str(e)[:150], flush=True)
    time.sleep(max(1, 60 - (time.time() - t0)))
print("done")
