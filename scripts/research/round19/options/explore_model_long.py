"""First sweep of the long side on MODELLED prices: straddles bought while DVOL is below its own median."""
from book import *
SG = {c: signals(c) for c in ("BTC", "ETH")}; STR["STG35"] = ((True, .35, 1), (False, .35, 1)); lo = lambda D: D.p365 < .5
def bk(fun, T, s, h=False, hold=None):
    tot = 0
    for c in SG:
        D = SG[c]; fr = np.where((D.index.dayofweek == 4) & fun(D))[0]; tot = tot + .5 * series(c, fr, T, STR[s], h, "M", hold=hold)[0]
    return tot["2021-07":]
def show(nm, r): print(f"{nm:30s}", " ".join(f"{k}={v}" for k, v in st(r).items()), "|", yr(r))
hi = bk(lambda D: D.p365 >= .5, 7, "-STD"); ib = bk(lambda D: D.p365 >= .5, 7, "IB50/10")
for T, h in ((14, None), (14, 7), (28, None), (28, 7), (28, 14), (28, 21), (42, 14), (42, 28)): show(f"lo STD{T}/{h}", bk(lo, T, "STD", hold=h))
for s in ("STG35", "STG25"): show(f"lo {s} 28", bk(lo, 28, s))
show("lo STDh 28", bk(lo, 28, "STD", True)); a = bk(lo, 28, "STD"); show("HI -STD7 + LO STD28", hi + a); show("HI IB7 + LO STD28", ib + a)
for q in (.4, .6): show(f"flip q{q}", bk(lambda D: D.p365 >= q, 7, "IB50/10") + bk(lambda D: D.p365 < q, 28, "STD"))
