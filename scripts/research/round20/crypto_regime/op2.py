from olib import *
ON = ptl(["corr30", "corrz", "corr90"]); print({c: SG[c].index[0] for c in SG}); X = {}
for nm, p in (("DVOL", DV), ("AS-ONE", ON), ("always", lambda D: 0 * D.p180 + 1)):
    for s, T in (("-PS30/10", 7), ("-PS30/10", 14), ("-PS30/10", 28), ("IB50/10", 7), ("IB50/10", 14), ("IC30/10", 7), ("IC30/10", 14), ("-CS30/10", 7)):
        x = nrm(bk(HIr(p), T, s))["2020-10":]; X[nm, "sell", s, T] = x; log("opt_state", f"{nm} sell {s} {T}", x)
    for s, T in (("STD", 7), ("STD", 14), ("STD", 28)):
        x = nrm(bk(LOr(p) if nm != "always" else HIr(p), T, s))["2020-10":]; X[nm, "buy", s, T] = x; log("opt_state", f"{nm} buy {s} {T}", x)
pd.to_pickle(X, DD / "op2.pkl")
P = pd.DataFrame({"dvol": DV(SG["BTC"]), "one": ON(SG["BTC"])}).dropna(); print("corr of the two signals", P.corr().iloc[0, 1].round(2))
