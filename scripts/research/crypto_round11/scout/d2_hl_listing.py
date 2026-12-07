"""Scout 2d (cont.): redo the 135 coins that got HTTP 429, with weekly candles (cheaper request weight) at 1.5 s a request; wait 65 s after any 429."""
import json, time, collections
from datetime import datetime, timezone
import probe_lib as P
iso = lambda t: datetime.fromtimestamp(int(t) / 1000, timezone.utc).strftime("%Y-%m-%d")
U = "https://api.hyperliquid.xyz/info"
rows = json.loads((P.OUT / "hl_listing_dates.json").read_text())
todo = [r for r in rows if r["first_1d_candle"] is None]
n429 = 0
for r in todo:
    for attempt in range(2):
        resp = P.get(U, method="POST", json_body={"type": "candleSnapshot", "req": {"coin": r["coin"], "interval": "1w", "startTime": 0, "endTime": 1796688000000}}, gap=1.5)
        if resp is not None and resp.status_code == 429:
            n429 += 1; time.sleep(65); continue
        break
    c = resp.json() if resp is not None and resp.status_code == 200 else []
    if c:
        r["first_1d_candle"] = iso(c[0]["t"]); r["last_1d_candle"] = iso(c[-1]["t"]); r["n_1d"] = len(c); r["res"] = "1w"
(P.OUT / "hl_listing_dates.json").write_text(json.dumps(rows))
yr = collections.Counter((r["first_1d_candle"] or "none")[:4] for r in rows)
print("429s waited:", n429, "| first-candle year counts:", dict(sorted(yr.items())))
print("still none:", [r["coin"] for r in rows if r["first_1d_candle"] is None][:20])
