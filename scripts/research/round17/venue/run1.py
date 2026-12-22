import itertools
from rules import *
P = pd.read_pickle(D / "panel_bb_design.pkl")
A, B = U("2021-01-01"), U("2024-01-01")
rows = []
for N, hi, lo, gate in itertools.product((1, 3, 7), (8, 16, 30), (0, 4), (None, 0, 10)):
    tr = trades(P, "binance", "bybit", N, hi, lo, gate)
    r = stats(tr, A, B)
    r2 = stats(trades(P, "binance", "bybit", N, hi, lo, gate, k=2.0), A, B)
    rows.append(dict(N=N, hi=hi, lo=lo, gate=gate, **r, yr2x=r2.get("yr")))
t = pd.DataFrame(rows)
t.to_csv(HERE / "route1_design.csv", index=False)
print(t.sort_values("odd", ascending=False).drop(columns=["busy", "n", "sharpe", "even"]).round(1).head(14).to_string(index=False))
