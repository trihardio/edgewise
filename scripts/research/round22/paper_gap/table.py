"""One line per account in the frozen ledgers: start, result, positions, trades, errors."""
import json, glob, os, sys
from datetime import datetime, UTC
SNAP = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "data", "snap_1505")
rows = []
for d in ("forward-bot", "forward-bot-idx"):
    for f in sorted(glob.glob(f"{SNAP}/{d}/*.json")):
        j = json.load(open(f)); n = os.path.basename(f)[:-5]
        if j.get("equity") is None: print("--", n, list(j)[:6]); continue
        t = lambda x: datetime.fromtimestamp(x, UTC).strftime("%d %H:%M") if isinstance(x, (int, float)) and x > 1e9 else str(x)
        rows.append((n, t(j.get("since")), t(j.get("last")), round(j["equity"]), round((j["equity"]/(j.get("balance") or (1e8 if d.endswith("idx") else 1e5))-1)*100, 2),
            len(j.get("positions") or []), len(j.get("shorts") or j.get("lots") or []), len(j.get("orders") or []), len(j.get("trades") or []), round(j.get("funding") or 0), round(j.get("cost") or 0), len(j["missed"]) if isinstance(j.get("missed"), list) else j.get("missed"), (j.get("error") or "")[:60], j.get("killed")))
for r in sorted(rows, key=lambda r: r[4]): print(*r, sep="|")
