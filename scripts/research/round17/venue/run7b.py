import itertools
from rules import *
P = pd.read_pickle(D / "panel_bb_design.pkl")
A, B = U("2021-01-01"), U("2024-01-01")
rows = []
for (N, cn), nx, lo, maxd in itertools.product(((7, None), (7, 1), (3, 1)), (3, 7), (0, -4), (60, 365)):
    kw = dict(N=N, hi=16, lo=lo, gate=0, cn=cn, nx=nx, maxd=maxd)
    tr = trades(P, "binance", "bybit", **kw)
    rows.append(dict(**kw, **stats(tr, A, B, slots=5), yr2x=stats(trades(P, "binance", "bybit", **kw, k=2.0), A, B, slots=5).get("yr")))
t = pd.DataFrame(rows)
t.to_csv(HERE / "route7b_design.csv", index=False)
print(t.drop(columns=["busy", "n", "sharpe", "hi", "gate"]).round(1).to_string(index=False))
