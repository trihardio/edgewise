import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib, sim, levels
vid, stage = sys.argv[1], sys.argv[2]
v = next(r for r in map(json.loads, open(lib.OUT / stage)) if r["id"] == vid)["v"]
P = sim.Panel()
out = {}
for name, kw in (("plain", dict(mode="plain")), ("pool", dict(mode="pool")), ("limit0.618", dict(mode="limit", f=0.618)), ("limit0.75", dict(mode="limit", f=0.75))):
    out[name] = levels.run_plan(P, v, **kw)
    print(name, out[name])
json.dump(out, open(lib.OUT / f"levels_{vid.replace('-','m')}.json", "w"), indent=1)
