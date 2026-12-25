"""One line per account in a frozen copy of the ledgers: start, last action, result, positions, trades, money paid.  table.py <snapshot>"""
import json, glob, os, sys
from datetime import datetime, UTC
SNAP = sys.argv[1]
def num(x): return round(sum(v for v in x.values() if isinstance(v, (int, float))) if isinstance(x, dict) else (x or 0))
def n(x): return len(x) if isinstance(x, (list, dict)) else (x or 0)
rows = []
for d in ("forward-bot", "forward-bot-idx"):
    for f in sorted(glob.glob(f"{SNAP}/{d}/*.json")):
        j = json.load(open(f)); name = os.path.basename(f)[:-5]
        if j.get("equity") is None: print("--", name, list(j)[:7]); continue
        t = lambda x: datetime.fromtimestamp(x, UTC).strftime("%d %H:%M") if isinstance(x, (int, float)) and x > 1e9 else str(x)
        base = j.get("balance") or (1e8 if d.endswith("idx") else 1e5)
        base = base if isinstance(base, (int, float)) else 1e5
        rows.append((name, t(j.get("since")), t(j.get("last")), round(j["equity"]), round((j["equity"] / base - 1) * 100, 2), n(j.get("positions")), n(j.get("shorts") or j.get("lots")),
                     n(j.get("orders")), n(j.get("trades")), num(j.get("funding")), num(j.get("cost")), n(j.get("missed")), str(j.get("error") or "")[:50], j.get("killed")))
for r in sorted(rows, key=lambda r: r[4]): print(*r, sep="|")
