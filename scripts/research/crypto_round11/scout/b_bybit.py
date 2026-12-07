"""Scout 2b: Bybit public data (public.bybit.com) and v5 public REST history depth. A few requests each, default client identity."""
import json
import re
from datetime import datetime, timezone

import probe_lib as P

ms = lambda s: int(datetime.fromisoformat(s).replace(tzinfo=timezone.utc).timestamp() * 1000)
iso = lambda t: datetime.fromtimestamp(int(t) / 1000, timezone.utc).strftime("%Y-%m-%d %H:%M")
out = {}

# public.bybit.com: directory listing
r = P.get("https://public.bybit.com/")
out["public_root"] = {"status": None if r is None else r.status_code, "ctype": None if r is None else r.headers.get("content-type"),
                      "links": re.findall(r'href="([^"]+)"', r.text)[:30] if r is not None and r.status_code == 200 else None,
                      "snippet": (r.text[:200] if r is not None else None)}
print("public.bybit.com root", out["public_root"], flush=True)
for sub in ["trading/BTCUSDT/", "spot/BTCUSDT/", "premium_index/BTCUSDT/", "spot_index/BTCUSDT/", "kline_for_metatrader4/BTCUSDT/"]:
    r = P.get("https://public.bybit.com/" + sub)
    d = {"status": None if r is None else r.status_code}
    if r is not None and r.status_code == 200:
        files = re.findall(r'href="([^"]+\.(?:csv\.gz|csv|zip|gz))"', r.text)
        d.update({"n_files": len(files), "first": files[0] if files else None, "last": files[-1] if files else None})
        if not files:
            d["snippet"] = r.text[:200]
    out["public_" + sub] = d
    print(sub, d, flush=True)

B = "https://api.bybit.com"
# v5: instruments (launch time gives the listing date of every linear perp)
r = P.get(B + "/v5/market/instruments-info", params={"category": "linear", "limit": 1000})
out["instruments"] = {"status": None if r is None else r.status_code}
if r is not None and r.status_code == 200:
    j = r.json()
    L = j["result"]["list"]
    out["instruments"].update({"n": len(L), "fields": sorted(L[0].keys())[:25], "launch_min": iso(min(int(x["launchTime"]) for x in L if x.get("launchTime"))),
                               "has_launchTime": sum(1 for x in L if x.get("launchTime")), "nextPageCursor": j["result"].get("nextPageCursor")})
else:
    out["instruments"]["body"] = r.text[:200] if r is not None else None
print("instruments", out["instruments"], flush=True)


def earliest(path, base, tsfield, step_ms, start_probe="2019-01-01", extra=None):
    """Page backwards from now until the endpoint returns nothing; report the oldest timestamp and pages."""
    end = ms("2026-12-08")
    oldest, pages, n = None, 0, 0
    while pages < 60:
        p = dict(base, endTime=end)
        r = P.get(B + path, params=p, gap=0.15)
        if r is None or r.status_code != 200:
            return {"status": None if r is None else r.status_code, "body": r.text[:150] if r is not None else None, "pages": pages}
        j = r.json()
        if j.get("retCode") != 0:
            return {"retCode": j.get("retCode"), "retMsg": j.get("retMsg"), "pages": pages}
        L = j["result"]["list"]
        if not L:
            break
        ts = [int(x[tsfield]) for x in L]
        oldest = min(ts)
        n += len(L)
        pages += 1
        if min(ts) >= end:
            break
        end = min(ts) - 1
    return {"oldest": iso(oldest) if oldest else None, "rows": n, "pages": pages, "limit_hit_60_pages": pages >= 60}


out["oi_1d_BTC"] = earliest("/v5/market/open-interest", {"category": "linear", "symbol": "BTCUSDT", "intervalTime": "1d", "limit": 200}, "timestamp", 0)
print("OI 1d BTCUSDT", out["oi_1d_BTC"], flush=True)
out["oi_1h_BTC_first_pages"] = earliest("/v5/market/open-interest", {"category": "linear", "symbol": "BTCUSDT", "intervalTime": "1h", "limit": 200}, "timestamp", 0)
print("OI 1h BTCUSDT", out["oi_1h_BTC_first_pages"], flush=True)
out["ratio_1d_BTC"] = earliest("/v5/market/account-ratio", {"category": "linear", "symbol": "BTCUSDT", "period": "1d", "limit": 500}, "timestamp", 0)
print("account-ratio 1d BTCUSDT", out["ratio_1d_BTC"], flush=True)
out["ratio_1h_BTC"] = earliest("/v5/market/account-ratio", {"category": "linear", "symbol": "BTCUSDT", "period": "1h", "limit": 500}, "timestamp", 0)
print("account-ratio 1h BTCUSDT", out["ratio_1h_BTC"], flush=True)
out["funding_BTC"] = earliest("/v5/market/funding/history", {"category": "linear", "symbol": "BTCUSDT", "limit": 200}, "fundingRateTimestamp", 0)
print("funding BTCUSDT", out["funding_BTC"], flush=True)
out["funding_ETH"] = earliest("/v5/market/funding/history", {"category": "linear", "symbol": "DOGEUSDT", "limit": 200}, "fundingRateTimestamp", 0)
print("funding DOGEUSDT", out["funding_ETH"], flush=True)
(P.OUT / "b_bybit.json").write_text(json.dumps(out, indent=1))
