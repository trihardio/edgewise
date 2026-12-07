"""Scout 2b (cont.): does Bybit OI / ratio / funding history exist for a CLOSED (delisted) linear perp?"""
from datetime import datetime, timezone
import probe_lib as P
iso = lambda t: datetime.fromtimestamp(int(t) / 1000, timezone.utc).strftime("%Y-%m-%d")
B = "https://api.bybit.com/v5/market"
r = P.get(B + "/instruments-info", params={"category": "linear", "limit": 1000, "status": "Closed"}, gap=0.3)
L = [x for x in r.json()["result"]["list"] if x["quoteCoin"] == "USDT" and x["contractType"] == "LinearPerpetual"]
pick = [x for x in L if 2022 <= datetime.fromtimestamp(int(x["launchTime"]) / 1000, timezone.utc).year <= 2023][:3]
for x in pick:
    s = x["symbol"]
    print(s, "launch", iso(x["launchTime"]), "delivery/close", iso(x["deliveryTime"]) if x.get("deliveryTime") not in (None, "0") else None, "status", x["status"], flush=True)
    for name, path, base, key in (("OI 1d", "/open-interest", {"intervalTime": "1d"}, "timestamp"), ("ratio 1d", "/account-ratio", {"period": "1d"}, "timestamp"), ("funding", "/funding/history", {}, "fundingRateTimestamp")):
        rr = P.get(B + path, params={"category": "linear", "symbol": s, "limit": 200, **base}, gap=0.2)
        try:
            j = rr.json(); d = j["result"]["list"]
            print("   ", name, rr.status_code, j.get("retCode"), len(d), (iso(d[-1][key]), iso(d[0][key]), sorted(d[0].keys())) if d else j.get("retMsg"), flush=True)
        except Exception as e:
            print("   ", name, rr.status_code, str(e)[:80])
