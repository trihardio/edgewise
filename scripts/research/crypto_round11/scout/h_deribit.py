"""Scout 2h: Deribit public API: DVOL history depth, funding history, historical option trades availability (all public, no key)."""
import json
from datetime import datetime, timezone
import probe_lib as P
ms = lambda s: int(datetime.fromisoformat(s).replace(tzinfo=timezone.utc).timestamp() * 1000)
iso = lambda t: datetime.fromtimestamp(int(t) / 1000, timezone.utc).strftime("%Y-%m-%d %H:%M")
D = "https://www.deribit.com/api/v2/public/"
def call(m, **p):
    r = P.get(D + m, params=p, gap=0.3)
    try:
        return (None if r is None else r.status_code), r.json()
    except Exception:
        return (None if r is None else r.status_code), None
for cur in ("BTC", "ETH"):
    for res in ("1D", "3600"):
        first = None
        for a in ("2019-01-01", "2020-01-01", "2021-01-01", "2021-03-01", "2021-06-01", "2022-01-01"):
            st, j = call("get_volatility_index_data", currency=cur, start_timestamp=ms(a), end_timestamp=ms(a) + 40 * 86400000, resolution=res)
            d = (j or {}).get("result", {}).get("data", [])
            if d:
                first = (a, iso(d[0][0]), len(d), d[0], (j["result"].get("continuation"))); break
        print("DVOL", cur, res, "status", st, "first window with data starting", first, flush=True)
st, j = call("get_volatility_index_data", currency="BTC", start_timestamp=ms("2021-01-01"), end_timestamp=ms("2026-12-08"), resolution="1D")
d = (j or {}).get("result", {}).get("data", []); print("DVOL BTC 1D 2021..now single call rows", len(d), (iso(d[0][0]), iso(d[-1][0])) if d else None, "continuation", (j or {}).get("result", {}).get("continuation"), "cols [ts,o,h,l,c]", d[0] if d else (j or {}).get("error"))
for a in ("2018-08-01", "2019-06-01", "2020-06-01", "2021-06-01"):
    st, j = call("get_funding_rate_history", instrument_name="BTC-PERPETUAL", start_timestamp=ms(a), end_timestamp=ms(a) + 5 * 86400000)
    d = (j or {}).get("result", []); print("funding BTC-PERPETUAL", a, st, len(d), (iso(d[0]["timestamp"]), d[0]) if d else (j or {}).get("error"), flush=True)
for a in ("2020-06-01", "2021-06-01", "2022-06-01", "2023-06-01"):
    st, j = call("get_last_trades_by_currency_and_time", currency="BTC", kind="option", start_timestamp=ms(a), end_timestamp=ms(a) + 3600000, count=50)
    d = (j or {}).get("result", {}).get("trades", []); print("option trades BTC", a, st, len(d), (iso(d[0]["timestamp"]), sorted(d[0].keys())[:14]) if d else (j or {}).get("error"), flush=True)
st, j = call("get_book_summary_by_currency", currency="BTC", kind="option"); print("book_summary option (current only):", st, len((j or {}).get("result", [])), sorted(j["result"][0].keys())[:14] if j and j.get("result") else None)
st, j = call("get_instruments", currency="BTC", kind="option", expired="true"); print("expired option instruments:", st, len((j or {}).get("result", [])))
