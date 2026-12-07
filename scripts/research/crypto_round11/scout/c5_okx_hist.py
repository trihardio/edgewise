"""Scout 2c (cont.): narrow the earliest OKX market-data-history date (8-day windows)."""
from datetime import datetime, timezone, timedelta
import probe_lib as P
ms = lambda s: int(datetime.fromisoformat(s).replace(tzinfo=timezone.utc).timestamp() * 1000)
iso = lambda t: datetime.fromtimestamp(int(t) / 1000, timezone.utc).strftime("%Y-%m-%d")
O = "https://www.okx.com/api/v5/public/market-data-history"
def span(mod, b):
    e = (datetime.fromisoformat(b) + timedelta(days=8)).strftime("%Y-%m-%d")
    r = P.get(O, params={"module": mod, "instType": "SWAP", "instIdList": "BTC-USDT-SWAP", "dateAggrType": "daily", "begin": ms(b), "end": ms(e)}, gap=1.1)
    j = r.json() if r is not None and r.status_code == 200 else {}
    d = sorted(int(g["dateTs"]) for dd in j.get("data", []) for det in dd.get("details", []) for g in det.get("groupDetails", []))
    return (iso(d[0]), iso(d[-1]), len(d)) if d else None
for mod, name, starts in ((3, "fundingrates", ["2022-03-01", "2022-06-01", "2022-09-01", "2022-11-01", "2022-12-01"]), (2, "candles", ["2021-01-01", "2021-04-01", "2021-07-01", "2021-10-01"]), (1, "trades", ["2021-01-01", "2022-01-01", "2023-01-01", "2024-01-01", "2025-01-01"])):
    for b in starts:
        print(name, b, span(mod, b), flush=True)
