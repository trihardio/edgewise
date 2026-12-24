"""The day rows of the crypto books in the frozen snapshot."""
import json, glob, os, sys
from datetime import datetime, UTC
SNAP = os.path.join(os.path.dirname(__file__), "data", "snap_1505")
for f in sorted(glob.glob(f"{SNAP}/forward-bot/*.json")):
    j = json.load(open(f)); n = os.path.basename(f)[:-5]
    for d in j.get("days") or []:
        if not isinstance(d, dict) or "t" not in d: continue
        print(n[:20], datetime.fromtimestamp(d["t"], UTC).strftime("%d %H:%M"), d["equity"], *(d.get(k) for k in ("ret_pct","price","funding","cost","longs","shorts","gross","net")))
