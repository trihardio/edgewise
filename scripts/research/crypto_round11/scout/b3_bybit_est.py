"""Scout 2b (cont.): Bybit linear perps count, launch dates, delisted contracts availability, request-count estimate for 1d OI / ratio / funding."""
import json, math
from datetime import datetime, timezone
import probe_lib as P
B = "https://api.bybit.com/v5/market/instruments-info"
res = {}
for status in ("Trading", "Closed"):
    r = P.get(B, params={"category": "linear", "limit": 1000, "status": status}, gap=0.3)
    j = r.json(); L = j["result"]["list"]; res[status] = {"http": r.status_code, "n": len(L), "cursor": j["result"].get("nextPageCursor")}
    usdt = [x for x in L if x["quoteCoin"] == "USDT" and x["contractType"] == "LinearPerpetual"]
    res[status]["usdt_perps"] = len(usdt)
    lt = sorted(int(x["launchTime"]) for x in usdt)
    res[status]["launch_min"] = datetime.fromtimestamp(lt[0] / 1000, timezone.utc).strftime("%Y-%m-%d") if lt else None
    res[status]["launch_by_year"] = {}
    for t in lt:
        y = datetime.fromtimestamp(t / 1000, timezone.utc).year; res[status]["launch_by_year"][y] = res[status]["launch_by_year"].get(y, 0) + 1
    if status == "Trading":
        end = datetime(2026, 12, 7, tzinfo=timezone.utc).timestamp() * 1000; floor = datetime(2020, 8, 5, tzinfo=timezone.utc).timestamp() * 1000
        days = [max(0, (end - max(t, floor)) / 86400000) for t in lt]
        res["est_1d_OI_pages"] = sum(math.ceil(d / 200) for d in days); res["est_1d_ratio_pages_limit500"] = sum(math.ceil(d / 500) for d in days)
        res["est_funding_pages_limit200"] = sum(math.ceil(d * 3 / 200) for d in days)  # 8h funding (more for 4h/1h coins)
        res["coin_days"] = int(sum(days))
    print(status, res[status], flush=True)
print({k: v for k, v in res.items() if k.startswith("est") or k == "coin_days"})
(P.OUT / "b3_bybit_est.json").write_text(json.dumps(res, indent=1))
