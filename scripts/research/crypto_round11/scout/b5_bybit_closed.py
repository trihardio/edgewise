"""Scout 2b (cont.): closed perp OI / ratio history needs endTime inside the contract's life."""
from datetime import datetime, timezone
import probe_lib as P
iso = lambda t: datetime.fromtimestamp(int(t) / 1000, timezone.utc).strftime("%Y-%m-%d")
B = "https://api.bybit.com/v5/market"
for s, end in (("10000NFTUSDT", 1726617600000), ("1000000VINUUSDT", 1707177600000)):
    for name, path, base in (("OI 1d", "/open-interest", {"intervalTime": "1d"}), ("ratio 1d", "/account-ratio", {"period": "1d"})):
        r = P.get(B + path, params={"category": "linear", "symbol": s, "limit": 200, "endTime": end, **base}, gap=0.2)
        j = r.json(); d = j["result"]["list"]
        print(s, name, r.status_code, j.get("retCode"), len(d), (iso(d[-1]["timestamp"]), iso(d[0]["timestamp"]), d[0]) if d else j.get("retMsg"), flush=True)
