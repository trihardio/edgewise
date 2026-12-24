"""The whole build again with other choices: no fronts after March 2024, fund fees given back, best tenth, everything above zero, four extra families."""
import numpy as np, pandas as pd
from w_mix import *; from sim import *
from w_attack import line
def go(tag, V, r, **k): c, ro = era(r.index); o = mix(V, r, c, ro, **k); line(tag, o[0]); return o
D = pd.read_pickle(H / "data/w_mix_base.pkl"); r, V, Y2 = D["r"], D["V"], D["Y2"]
go("best tenth", V, r, Y=Y2, share=.1); go("all above zero", V, r, Y=Y2, share=1.)
F = facts(r); E = dict(V); E["skew"] = {k: rank(F[k]) for k in F if k.startswith("skew")}; E["calm"] = {k: rank(F[k]) for k in F if k.startswith("calm")}; E["reversal"] = {k: rank(F[k]) for k in F if k.startswith("reversal")}; E["season"] = {"season": rank(F["season"])}
o = go("with skew, calm, reversal, season", E, r); print({a: [y for y in range(1995, 2027) if o[4][(a, y)]] for a in ("skew", "calm", "reversal", "season", "value", "positions", "positions in groups")})
for t, kw in {"no fronts after March 2024": dict(drop_fronts=True), "fund fees given back": dict(fee=True)}.items(): q = full(**kw)[0]; go(t, versions(q), q)
