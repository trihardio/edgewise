import itertools
from rules import *
P = pd.read_pickle(D / "panel_bb_design.pkl")
A, B = U("2021-01-01"), U("2024-01-01")
rows = []
for N, hi, gate, cn in itertools.product((3, 7), (8, 16), (0,), (None, .5, 1, 2)):
    kw = dict(N=N, hi=hi, lo=0, gate=gate, cn=cn)
    tr = trades(P, "binance", "bybit", **kw)
    rows.append(dict(**kw, **stats(tr, A, B, slots=5), yr2x=stats(trades(P, "binance", "bybit", **kw, k=2.0), A, B, slots=5).get("yr")))
t = pd.DataFrame(rows)
t.to_csv(HERE / "route7_design.csv", index=False)
print(t.drop(columns=["busy", "n", "sharpe", "lo", "gate"]).round(1).to_string(index=False))
x = trades(P, "binance", "bybit", 7, 16, 0, 0)
print(x.groupby(x.t.dt.year).agg(n=("net", "size"), win=("net", lambda v: (v > 0).mean() * 100), net=("net", lambda v: v.mean() * 100), s=("s", "median"), days=("days", "median"), up=("up", lambda v: v.max() * 100)).round(1))
print(x.sort_values("net")[["t", "coin", "side", "s", "fund", "gap", "net", "days", "up"]].round(3).iloc[[0, 1, 2, 3, -4, -3, -2, -1]].to_string())
print("best 10 trades share", round(x.net.nlargest(10).sum() / x.net.sum(), 2))
