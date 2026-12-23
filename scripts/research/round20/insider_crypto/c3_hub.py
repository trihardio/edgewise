"""First-holder wallet sends tokens to an address that was ALREADY a hub that day (200+ earlier transfers of the token). Usage: c3_hub.py first | new"""
import json
import sys

import numpy as np
import pandas as pd

from ev import D, fwd, market, panel, tstat
from evbook import Sim
from stats import log, st, yr

J = pd.DataFrame([dict(coin=x["k"][0], ts=x["k"][1], to=x["k"][2], v=x["v"], t50=x["t50"], t200=x["t200"], partners=x["partners"], set=x["set"]) for x in map(json.loads, (D / "hops2.jsonl").open())])
if sys.argv[1] == "first":  # the quiet receivers of the first coins were read before: they are not hubs
    J0 = [json.loads(x) for x in (D / "hops.jsonl").open()]
    J = pd.concat([J[J.set == "first"], pd.DataFrame([dict(coin=x["k"][0], ts=x["k"][1], to=x["k"][2], v=x["v"], set="first") for x in J0 if (x["n"] or 0) < 200])])
else:
    J = J[J.set == "new"]
J["t"] = pd.to_datetime(J.ts, unit="s").astype("datetime64[ns]")
J["hub200"], J["hub50"] = J.t200 <= J.ts, J.t50 <= J.ts
J["later"] = J.t200 > J.ts
o, f, q = panel()
o, f, q = (x[x.index >= "2021-01-01"] for x in (o, f, q))
r, liq, m = market(o, f, q, 1e6)
J = J[J.coin.isin(o.columns) & (J.t < o.index[-1])]
print(sys.argv[1], "events", len(J), "coins", J.coin.nunique())
for nm, e in (("hub 200+ that day", J[J.hub200]), ("hub 50+ that day", J[J.hub50]), ("became a hub later", J[J.later]), ("not a hub", J[~J.hub50 & ~J.later])):
    X = fwd(e, r, m, (6, 18, 42, 84, 180))
    print(f"{nm:20s} 1d 3d 7d 14d 30d ", "  ".join("%+.2f(%+.1f)" % tstat(X[f"x{b}"], X.t.dt.normalize())[:2] for b in (6, 18, 42, 84, 180)), "n", int(X.x42.notna().sum()), "coins", X[X.x42.notna()].coin.nunique())
S = Sim(o, f, q, 1e6)
R = []
rng = np.random.default_rng(0)
for nm, e in (("hub200", J[J.hub200]), ("hub50", J[J.hub50])):
    for h in (42, 84, 180):
        d, tr = S.run(e.assign(side=-1), h, detail=True, risk=.05)
        n = []
        for _ in range(100):
            e1 = e.assign(side=-1, t=e.t + pd.to_timedelta(rng.uniform(-90, 90, len(e)), unit="D"))
            n.append(S.run(e1[(e1.t > o.index[0]) & (e1.t < o.index[-1])], h, detail=True, risk=.05)[1].r.mean())
        R.append(dict(name=f"{sys.argv[1]}|{nm}|{h}", **st(d)))
        d.rename("ret").rename_axis("date").to_csv(D / f"hub_{sys.argv[1]}_{nm}_{h}.csv")
        print(nm, h, st(d), yr(d), f"trades {len(tr)} avg {tr.r.mean() * 100:.2f}% t {tr.r.mean() / tr.r.std() * len(tr) ** .5:.1f} win {(tr.r > 0).mean():.2f} | same coin, date moved: {np.mean(n) * 100:.2f}%, as good {np.mean(np.array(n) >= tr.r.mean()):.2f}")
log("chain_hub", R)
