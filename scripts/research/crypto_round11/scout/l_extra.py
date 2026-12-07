"""Scout extra: Gate.io futures contract_stats / liq_orders, BitMEX funding+liquidation+public data, Binance bookDepth start for alts,
Fear & Greed (alternative.me). Default client identity; a few requests each."""
import json
from datetime import datetime, timezone
import probe_lib as P
ms = lambda s: int(datetime.fromisoformat(s).replace(tzinfo=timezone.utc).timestamp())
iso = lambda t: datetime.fromtimestamp(int(t), timezone.utc).strftime("%Y-%m-%d %H:%M")
G = "https://api.gateio.ws/api/v4/futures/usdt"
def jj(url, params=None, gap=0.4):
    r = P.get(url, params=params, gap=gap)
    try:
        return (None if r is None else r.status_code), r.json(), r
    except Exception:
        return (None if r is None else r.status_code), None, r
for iv in ("1d", "1h", "5m"):
    for a in ("2021-01-01", "2022-06-01", "2023-06-01", "2024-06-01", "2025-06-01", "2026-06-01"):
        st, d, r = jj(G + "/contract_stats", {"contract": "BTC_USDT", "interval": iv, "from": ms(a), "limit": 5})
        print("gate contract_stats BTC_USDT", iv, "from", a, "->", st, (len(d), iso(d[0]["time"]), sorted(d[0].keys())) if isinstance(d, list) and d else (str(d)[:120] if not isinstance(d, list) else "empty"), flush=True)
        if iv != "1d" and isinstance(d, list) and d: break
st, d, r = jj(G + "/liq_orders", {"contract": "BTC_USDT", "limit": 5}); print("gate liq_orders", st, (len(d), iso(d[0]["time"]), d[0]) if isinstance(d, list) and d else str(d)[:150], flush=True)
st, d, r = jj(G + "/liq_orders", {"contract": "BTC_USDT", "limit": 5, "from": ms("2025-01-01"), "to": ms("2025-01-02")}); print("gate liq_orders 2025-01-01 window", st, (len(d), iso(d[0]["time"])) if isinstance(d, list) and d else str(d)[:150], flush=True)
st, d, r = jj(G + "/contracts", {"limit": 5}); print("gate contracts fields", st, sorted(d[0].keys())[:30] if isinstance(d, list) and d else str(d)[:100], flush=True)
st, d, r = jj(G + "/funding_rate", {"contract": "BTC_USDT", "limit": 3, "from": ms("2020-01-01")}); print("gate funding_rate from 2020", st, str(d)[:200], flush=True)
# BitMEX
B = "https://www.bitmex.com/api/v1"
st, d, r = jj(B + "/funding", {"symbol": "XBTUSD", "count": 2, "reverse": "false"}); print("bitmex funding XBTUSD first", st, str(d)[:240], flush=True)
st, d, r = jj(B + "/liquidation", {"count": 2, "reverse": "false"}); print("bitmex liquidation oldest", st, str(d)[:240], flush=True)
st, d, r = jj(B + "/insurance", {"count": 2, "reverse": "false"}); print("bitmex insurance oldest", st, str(d)[:200], flush=True)
r = P.get("https://public.bitmex.com/?prefix=data/trade/2016"); print("bitmex public data listing", None if r is None else r.status_code, None if r is None else len(r.content), flush=True)
# Binance bookDepth start for alts
for s in ("ETHUSDT", "ENAUSDT", "GALAUSDT"):
    k, _, st = P.s3_list(f"data/futures/um/daily/bookDepth/{s}/", max_pages=1)
    z = [x for x in k if x[0].endswith(".zip")]; print("binance bookDepth", s, st, z[0][0][-14:-4] if z else None, "median KB", sorted(x[1] for x in z)[len(z)//2]//1000 if z else None, flush=True)
# Fear & Greed
st, d, r = jj("https://api.alternative.me/fng/", {"limit": 0, "format": "json"}); 
if isinstance(d, dict) and d.get("data"):
    dd = d["data"]; print("alternative.me fng", st, len(dd), "newest", iso(dd[0]["timestamp"]), "oldest", iso(dd[-1]["timestamp"]), flush=True)
else: print("alternative.me fng", st, str(d)[:150])
