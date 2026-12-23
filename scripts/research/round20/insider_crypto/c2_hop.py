"""First-holder wallets whose tokens reached a labelled exchange wallet within 3 days, against sends that did not (as far as the labels show)."""
import json

import numpy as np
import pandas as pd

from ev import D, fwd, market, panel, tstat
from evbook import Sim
from stats import log, st, yr

J = pd.DataFrame([dict(coin=x["k"][0], ts=x["k"][1], v=x["v"], hit=x["hit"], n=x["n"]) for x in map(json.loads, (D / "hops.jsonl").open())])
J["busy"] = J.n.fillna(0) >= 200
J["ex"] = J.hit.notna()
J["t"] = pd.to_datetime([h[0] if isinstance(h, list) else t for h, t in zip(J.hit, J.ts)], unit="s").astype("datetime64[ns]")
o, f, q = panel()
o, f, q = (x[x.index >= "2021-01-01"] for x in (o, f, q))
r, liq, m = market(o, f, q, 1e6)
J = J[J.coin.isin(o.columns) & (J.t < o.index[-1])]
print("events", len(J), "reached an exchange", int(J.ex.sum()), "coins", J[J.ex].coin.nunique(), J[J.ex].groupby(J.t.dt.year).size().to_dict(), "receiver too busy to tell", int((J.busy & ~J.ex).sum()))
for nm, e in (("to an exchange", J[J.ex]), ("quiet wallet, not seen", J[~J.ex & ~J.busy]), ("busy receiver", J[J.busy & ~J.ex])):
    X = fwd(e, r, m, (6, 18, 42, 84, 180))
    print(f"{nm:24s} 1d 3d 7d 14d 30d ", "  ".join("%+.2f(%+.1f)" % tstat(X[f"x{b}"], X.t.dt.normalize())[:2] for b in (6, 18, 42, 84, 180)), "n", int(X.x42.notna().sum()))
S = Sim(o, f, q, 1e6)
R = []
for nm, e in (("ex", J[J.ex]), ("ex+busy", J[J.ex | J.busy])):
    for h in (18, 42, 84, 180):
        d, tr = S.run(e.assign(side=-1), h, detail=True, risk=.05)
        R.append(dict(name=f"{nm}|{h}", **st(d)))
        print(nm, h, st(d), yr(d), "trades", len(tr), "avg %.2f%% win %.2f" % (tr.r.mean() * 100, (tr.r > 0).mean()))
log("chain_hop", R)
