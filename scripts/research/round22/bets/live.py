"""Order books of tonight's 15-minute markets every ~8 s with Binance's best prices beside them -> data/live_<start>.jsonl. live.py UNTIL(HH:MM local). Reads public data, places nothing."""
import sys, time, json, datetime as dt, requests
from zoneinfo import ZoneInfo
from kal import K, S, D
CO = "BTC ETH SOL XRP DOGE HYPE ZEC BNB NEAR".split(); MET = {"GOLD": "XAUUSDT", "SILVER": "XAGUSDT", "WTI": "CLUSDT", "COPPER": "COPPERUSDT", "NATGAS": "NATGASUSDT"}
SYM = {f"{c}USDT" for c in CO} | set(MET.values()); NY = ZoneInfo("America/New_York")
end = dt.datetime.combine(dt.date.today(), dt.time(*map(int, sys.argv[1].split(":")))).timestamp(); out = open(D / f"live_{time.strftime('%m%d_%H%M')}.jsonl", "a"); strikes = {}

def names(t):
    c = dt.datetime.fromtimestamp((int(t) // 900 + 1) * 900, NY); e = c.strftime("%y%b%d%H%M").upper()
    return [f"KX{s}15M-{e}-{c:%M}" for s in CO + list(MET)] + [f"KXCRYPTOLEAD15M-{e}-{x}" for x in ("BTC", "ETH", "SOL", "XRP", "HYPE")]

while time.time() < end:
    t0 = time.time()
    try:
        n = names(t0); a = time.time(); r = S.get(K + "/markets/orderbooks", params=[("tickers", x) for x in n], timeout=15); b = time.time()
        p = S.get("https://fapi.binance.com/fapi/v1/ticker/bookTicker", timeout=15).json(); c = time.time(); new = [x for x in n if x not in strikes and t0 % 900 > 40]
        if new:
            for m in S.get(K + "/markets", params={"tickers": ",".join(new), "limit": 100}, timeout=15).json()["markets"]: strikes[m["ticker"]] = m.get("floor_strike")
            for x in new: strikes.setdefault(x, None)
        out.write(json.dumps({"a": round(a, 2), "b": round(b, 2), "c": round(c, 2), "books": {o["ticker"]: [o["orderbook_fp"]["yes_dollars"][-6:], o["orderbook_fp"]["no_dollars"][-6:]] for o in r.json()["orderbooks"]}, "px": {q["symbol"]: [q["bidPrice"], q["askPrice"]] for q in p if q["symbol"] in SYM}, "strike": {x: strikes.get(x) for x in new}}) + "\n"); out.flush()
    except Exception as e: print(time.strftime("%H:%M:%S"), type(e).__name__, str(e)[:150], flush=True); time.sleep(5)
    time.sleep(max(0, 8 - (time.time() - t0)))
print("done")
