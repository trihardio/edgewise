"""Compact view of the frozen ledgers: show.py [file ...]  (keys and sizes, or the content of one ledger)."""
import json, sys, glob, os
SNAP = os.path.join(os.path.dirname(__file__), "data", "snap_1505")
def sz(v): return f"[{len(v)}]" if isinstance(v, (list, dict)) else str(v)[:22]
if len(sys.argv) == 1:
    for d in ("forward-bot", "forward-bot-idx"):
        for f in sorted(glob.glob(f"{SNAP}/{d}/*.json")):
            j = json.load(open(f))
            print(os.path.basename(f)[:-5], " ".join(f"{k}={sz(v)}" for k, v in j.items()))
else:
    print(json.dumps(json.load(open(glob.glob(f"{SNAP}/*/{sys.argv[1]}.json")[0]))[sys.argv[2]] if len(sys.argv) > 2 else json.load(open(glob.glob(f"{SNAP}/*/{sys.argv[1]}.json")[0])), indent=None)[:12000])
