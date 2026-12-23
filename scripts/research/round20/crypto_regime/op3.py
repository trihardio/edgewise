from olib import *
ON = ptl(["corr30", "corrz", "corr90"]); mixp = lambda a: (lambda D: a * ON(D).fillna(.5) + (1 - a) * DV(D)); X = {}
BUY = [("STD", 7), ("STD", 14), ("STD", 21), ("STD", 28), ("STD", 42), ("STG25", 14), ("STG25", 28)]; SELL = [("-PS30/10", 7), ("-PS30/10", 14), ("-PS30/10", 28), ("IC30/10", 7), ("IC30/10", 14), ("IB50/10", 7)]
for a in (0, .3, .5, 1):
    b = sum(nrm(bk(LOr(mixp(a)), T, s)) for s, T in BUY) / len(BUY); s_ = sum(nrm(bk(HIr(mixp(a)), T, s)) for s, T in SELL) / len(SELL)
    X[a] = (b + s_)["2021":]; log("opt_state", f"whole book, state share {a}", X[a]); log("opt_state", f"  buy leg {a}", b["2021":]); log("opt_state", f"  sell leg {a}", s_["2021":])
    both = lambda D, f: np.minimum(f(DV)(D), f(ON)(D).fillna(1))
b = sum(nrm(bk(lambda D: both(D, LOr), T, s)) for s, T in BUY) / len(BUY); s_ = sum(nrm(bk(lambda D: both(D, HIr), T, s)) for s, T in SELL) / len(SELL); log("opt_state", "both signals must agree", (b + s_)["2021":])
