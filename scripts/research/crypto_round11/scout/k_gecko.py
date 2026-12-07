"""Scout 2k: CoinGecko public API without a key (history of market cap / circulating supply / FDV). One request every 7 s, default identity."""
import json, time
from datetime import datetime, timezone
import probe_lib as P
G = "https://api.coingecko.com/api/v3"
iso = lambda t: datetime.fromtimestamp(int(t) / 1000, timezone.utc).strftime("%Y-%m-%d")
def g(path, params=None):
    r = P.get(G + path, params=params, gap=7)
    try:
        return r.status_code, r.json(), r
    except Exception:
        return (None if r is None else r.status_code), None, r
res = {}
st, d, r = g("/coins/ethereum/market_chart", {"vs_currency": "usd", "days": "max", "interval": "daily"})
res["market_chart_max"] = {"status": st, "msg": (str(d)[:200] if st != 200 else None), "rows": len(d["market_caps"]) if st == 200 else None, "first": iso(d["market_caps"][0][0]) if st == 200 else None}
print("market_chart days=max", res["market_chart_max"], flush=True)
st, d, r = g("/coins/ethereum/market_chart", {"vs_currency": "usd", "days": "365", "interval": "daily"})
res["market_chart_365"] = {"status": st, "msg": (str(d)[:160] if st != 200 else None), "rows": len(d["market_caps"]) if st == 200 else None, "first": iso(d["market_caps"][0][0]) if st == 200 else None}
print("market_chart days=365", res["market_chart_365"], flush=True)
st, d, r = g("/coins/ethereum/market_chart/range", {"vs_currency": "usd", "from": 1609459200, "to": 1640995200})
res["range_2021"] = {"status": st, "msg": (str(d)[:200] if st != 200 else None), "rows": len(d["market_caps"]) if st == 200 else None}
print("market_chart/range 2021", res["range_2021"], flush=True)
st, d, r = g("/coins/ethereum/history", {"date": "01-06-2022", "localization": "false"})
res["history_date"] = {"status": st, "msg": (str(d)[:200] if st != 200 else None), "market_data_keys": sorted(d.get("market_data", {}).keys())[:8] if st == 200 else None, "has_circ": ("circulating_supply" in d.get("market_data", {})) if st == 200 else None}
print("coins/{id}/history?date=2022-06-01", res["history_date"], flush=True)
st, d, r = g("/coins/markets", {"vs_currency": "usd", "per_page": 5, "page": 1})
res["markets_now"] = {"status": st, "fields": sorted(d[0].keys())[:30] if st == 200 and d else (str(d)[:150])}
print("coins/markets (current snapshot) fields", res["markets_now"], flush=True)
(P.OUT / "k_gecko.json").write_text(json.dumps(res, indent=1))
