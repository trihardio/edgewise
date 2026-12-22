import itertools
from rules import *
P = pd.read_pickle(D / "panel_bb_design.pkl"); P["elig"] = eligible(P, 60)
A, B = U("2021-01-01"), U("2024-01-01")
rows = []
for N, pay, cn in itertools.product((3, 7, 14), (4, 6, 9), (None, 1, 2)):
    kw = dict(N=N, hi=("pay", pay), lo=-4, gate=0, cn=cn)
    tr = trades(P, "binance", "bybit", **kw)
    rows.append(dict(kw, hi=pay, **stats(tr, A, B, 5, .8), yr2x=stats(trades(P, "binance", "bybit", **kw, k=2.0), A, B, 5, .8).get("yr"), stress=stress(tr, P, A, B, 5, .8)["a"][0]))
t = pd.DataFrame(rows)
t.to_csv(HERE / "routeA2_design.csv", index=False)
print(t.drop(columns=["busy", "n", "sharpe", "lo", "gate"]).round(1).to_string(index=False))
