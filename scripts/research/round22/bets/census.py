"""What number ladders are on file (round 21's lists): events, traded markets, median volume."""
import json, glob, collections, re
from kal import D
MK = D.parents[2] / "round21/wildcard/data/mk"; S = sorted({re.sub(r"_(historical|markets)_\d+\.json", "", f.split("/")[-1]) for f in glob.glob(f"{MK}/*.json")})
for s in S:
    if "GASD" in s or "HIGH" in s: continue
    m = {x["t"]: x for f in glob.glob(f"{MK}/{s}_*.json") for l in open(f) if l.strip() for x in json.loads(l)["m"]}; g = [x for x in m.values() if x["st"] in ("greater", "greater_or_equal") and float(x["v"] or 0) > 0 and x["r"] in ("yes", "no")]
    if not g: print(s, len(m), "none"); continue
    e = {x["e"] for x in g}; v = sorted(float(x["v"]) for x in g); print(f"{s:16s} events {len(e):4d} markets {len(g):5d} {min(x['c'] for x in g)[:10]} {max(x['c'] for x in g)[:10]} median volume {v[len(v) // 2]:.0f} yes {sum(x['r'] == 'yes' for x in g) / len(g):.2f}")
