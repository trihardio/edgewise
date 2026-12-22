import itertools, sys
from rules import *
P = binance_hl(U("2025-03-01")); P["elig"] = eligible(P, 40)
A, B = U("2023-06-01"), U("2025-03-01")
print("coins", P["o_a"].shape[1])
rows = []
for N, pay, lo, gate, cn in itertools.product((3, 7), (4, 6, 9), (0, -4), (None, 0), (None, 1)):
    kw = dict(N=N, hi=("pay", pay), lo=lo, gate=gate, cn=cn)
    tr = trades(P, "binance", "hl", **kw)
    rows.append(dict(kw, hi=pay, **stats(tr, A, B, slots=5, lev=.8), yr2x=stats(trades(P, "binance", "hl", **kw, k=2.0), A, B, slots=5, lev=.8).get("yr")))
t = pd.DataFrame(rows)
t.to_csv(HERE / "route_hl_design.csv", index=False)
print(t.drop(columns=["busy", "n", "sharpe"]).round(1).to_string(index=False))
