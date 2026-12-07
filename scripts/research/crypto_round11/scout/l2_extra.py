"""Scout extra (cont.): Gate.io liq_orders depth with 1-hour windows; BitMEX public bucket listing (first/last trade file)."""
import re
from datetime import datetime, timezone
import probe_lib as P
ms = lambda s: int(datetime.fromisoformat(s).replace(tzinfo=timezone.utc).timestamp())
G = "https://api.gateio.ws/api/v4/futures/usdt/liq_orders"
for a in ("2026-12-05T12:00:00", "2026-11-15T12:00:00", "2026-10-15T12:00:00", "2026-09-15T12:00:00", "2026-06-15T12:00:00", "2026-01-15T12:00:00", "2025-06-15T12:00:00", "2024-06-15T12:00:00"):
    r = P.get(G, params={"contract": "BTC_USDT", "from": ms(a), "to": ms(a) + 3599, "limit": 100}, gap=0.4)
    try:
        d = r.json()
    except Exception:
        d = None
    print("gate liq_orders 1h window", a, r.status_code, len(d) if isinstance(d, list) else str(d)[:120], flush=True)
r = P.get("https://public.bitmex.com/?prefix=data/trade/")
keys = re.findall(r"<Key>(.*?)</Key>", r.text); sizes = re.findall(r"<Size>(\d+)</Size>", r.text)
print("bitmex public bucket (first page, prefix data/trade/):", r.status_code, len(keys), keys[:2], keys[-2:], "sizes", sizes[:2], "truncated:", "<IsTruncated>true" in r.text)
r = P.get("https://public.bitmex.com/?prefix=data/", params={"delimiter": "/"})
print("bitmex data/ prefixes:", re.findall(r"<Prefix>(.*?)</Prefix>", r.text)[:12])
