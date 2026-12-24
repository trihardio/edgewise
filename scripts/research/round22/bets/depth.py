"""How many contracts stand at the best price of TruEV strikes near the money, tonight's books."""
from lib import *
import json
R = []
for f in glob.glob(str(D / "data/live3_*.jsonl")):
    for l in open(f):
        j = json.loads(l)
        for m, (ye, no) in j["books"].items():
            if not ye or not no: continue
            yb, nb = [(float(a), float(n)) for a, n in ye], [(float(a), float(n)) for a, n in no]; b, a = max(yb)[0], 1 - max(nb)[0]
            for s, bk, best in (("NO", yb, b), ("YES", nb, 1 - a)): R.append((j["b"], m, s, 1 - best, a - b, sum(n for p, n in bk if p >= best - 1e-9), sum(n for p, n in bk if p >= best - .03 - 1e-9), (a + b) / 2))
d = pd.DataFrame(R, columns="ts t side price spread n1 n3 mid".split()); d = d[d.mid.between(.1, .9)]; h = pd.to_datetime(d.ts, unit="s").dt.hour; print("snapshots", d.ts.nunique(), "strikes", d.t.nunique(), "spread median c", round(100 * d.spread.median())); print(d.groupby([h, "side"])[["n1", "n3"]].describe(percentiles=[.25, .5]).loc[:, lambda c: [k for k in c.columns if k[1] in ("25%", "50%", "mean", "count")]].round(0).to_string())
