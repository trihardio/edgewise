"""What changed in every ledger between two frozen copies.  changed.py <old> <new>"""
import json, sys, glob, os
a, b = sys.argv[1:3]
for d in ("forward-bot", "forward-bot-idx"):
    for f in sorted(glob.glob(f"{b}/{d}/*.json")):
        n = os.path.basename(f); j = json.load(open(f)); p = f"{a}/{d}/{n}"
        if not os.path.exists(p): print("NEW", n[:-5], j.get("equity")); continue
        i = json.load(open(p)); c = []
        for k in j:
            if k in ("checked", "history", "curve") or i.get(k) == j[k]: continue
            u, v = i.get(k), j[k]
            c.append(f"{k}:{len(u) if isinstance(u, (list, dict)) else str(u)[:16]}>{len(v) if isinstance(v, (list, dict)) else str(v)[:16]}")
        if c: print(n[:-5], " ".join(c)[:230])
