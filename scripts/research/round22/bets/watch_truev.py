"""When does the answer of TruEV become public? Every 10 minutes: Kalshi's status and best prices of yesterday's index day while it is still open. watch_truev.py YYYY-MM-DD HOURS
Truflation's page shows the number only in a browser: open truflation.com/marketplace/ev-index by hand between 00:00 and 05:00 UTC and write the time down beside this log."""
import sys, json
from kal import get, time, D
day, hours = sys.argv[1], float(sys.argv[2]); e = "KXTRUEV-" + time.strftime("%y%b%d", time.strptime(day, "%Y-%m-%d")).upper(); end = time.time() + hours * 3600
with open(D / f"watch_{day}.jsonl", "a", encoding="utf-8") as f:
    while time.time() < end:
        M = get("/markets", event_ticker=e, limit=100)["markets"]
        f.write(json.dumps({"utc": time.strftime("%m-%d %H:%M", time.gmtime()), "m": [(m["floor_strike"], m["status"], m["yes_bid_dollars"], m["yes_ask_dollars"], m.get("expiration_value"), m["volume_fp"]) for m in M]}) + "\n"); f.flush(); time.sleep(600)
