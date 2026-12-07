"""Scout 2c (cont.): OKX per-contract L/S ratio and OI history at slow pace (1 request a second), plus the historical-data download API."""
import json
from datetime import datetime, timezone
import probe_lib as P
iso = lambda t: datetime.fromtimestamp(int(t) / 1000, timezone.utc).strftime("%Y-%m-%d %H:%M")
O = "https://www.okx.com"
def walk(path, base, label, maxpages=25):
    end, rows, pages, oldest, msg = None, 0, 0, None, None
    while pages < maxpages:
        p = dict(base)
        if end: p["end"] = end
        r = P.get(O + path, params=p, gap=1.1)
        if r is None or r.status_code != 200:
            msg = f"HTTP {None if r is None else r.status_code}"; break
        j = r.json()
        if j.get("code") != "0": msg = j.get("code") + ":" + j.get("msg", "")[:60]; break
        d = j["data"]
        if not d: break
        ts = [int(x[0]) for x in d]; rows += len(d); pages += 1; oldest = min(ts); end = str(oldest - 1)
    print(label, {"rows": rows, "pages": pages, "oldest": iso(oldest) if oldest else None, "stop": msg or ("maxpages" if pages >= maxpages else "empty page")}, flush=True)
walk("/api/v5/rubik/stat/contracts/long-short-account-ratio-contract", {"instId": "BTC-USDT-SWAP", "period": "1D"}, "L/S ratio per contract 1D")
walk("/api/v5/rubik/stat/contracts/open-interest-history", {"instId": "BTC-USDT-SWAP", "period": "1H"}, "OI history per contract 1H", maxpages=8)
walk("/api/v5/rubik/stat/contracts/open-interest-history", {"instId": "BTC-USDT-SWAP", "period": "5m"}, "OI history per contract 5m", maxpages=4)
# historical market data download API (daily/monthly files)
for mod in (1, 2, 3, 4, 5):
    r = P.get(O + "/api/v5/public/market-data-history", params={"module": mod, "instType": "SWAP", "instIdList": "BTC-USDT-SWAP", "dateAggrType": "daily", "begin": "1767225600000", "end": "1767744000000"}, gap=1.1)
    print("market-data-history module", mod, None if r is None else r.status_code, (r.text[:260] if r is not None else None), flush=True)
