"""Final book on real-trade prices. LO leg: long at-the-money straddles, weight ramps from 1 at the 25th percentile of DVOL to 0 at the 75th.
HI leg: short defined-risk put spreads / condors, the mirror ramp. Rolling choice of tenor and structure from earlier years. Saves data/F_<cm>.pkl"""
from simple import *
LOR = lambda D: (2 * (.75 - P(D))).clip(0, 1); HIR = lambda D: (2 * (P(D) - .25)).clip(0, 1)
LO = [("STD", t) for t in (7, 14, 21, 28, 42)] + [("STG25", t) for t in (14, 28)]; CAP_ = [("-PS30/10", 7), ("-PS30/10", 14), ("-PS30/10", 28), ("IB50/10", 7), ("IC30/10", 7), ("IC30/10", 14)]; NAK = [("-P25", 7), ("-P25", 14), ("-P25", 28), ("-STD", 7)]
def fam(cm=1.0):
    f = H / f"data/F_{cm:g}{chr(95)+str(EH) if EH != 1 else str()}.pkl"
    if f.exists(): return pickle.load(open(f, "rb"))
    d = {}
    for s, t in LO: d["lo", s, t] = {c: bk(LOR, t, s, coins=(c,), cm=cm) for c in ("BTC", "ETH")}
    for s, t in CAP_ + NAK: d["hi", s, t] = {c: bk(HIR, t, s, coins=(c,), cm=cm) for c in ("BTC", "ETH")}
    pickle.dump(d, open(f, "wb")); return d
def both(d, k): return .5 * (d[k]["BTC"] + d[k]["ETH"])
def rollf(d, hi, first=2021, how="pick"):
    X = pd.DataFrame({k: both(d, k) for k in d}); X.columns = X.columns.to_flat_index(); L = [("lo", *k) for k in LO]; Hh = [("hi", *k) for k in hi]; o = []; pk = {}
    for y in range(first, 2027):
        s = X.loc[:str(y - 1)]; s = s.mean() / s.std(); n = X.loc[str(y)]
        if how == "pick": a, b = s[L].idxmax(), s[Hh].idxmax(); o.append(n[a] + n[b] * (s[b] > 0)); pk[y] = (a[1:], b[1:])
        else: g = [k for k in L if s[k] > 0]; h = [k for k in Hh if s[k] > 0]; o.append(n[g].mean(axis=1) + (n[h].mean(axis=1) if h else 0))
    return pd.concat(o), pk
if __name__ == "__main__":
    for cm in (1.0, 2.0):
        d = fam(cm); print("== costs x", cm)
        if cm == 1:
            for k in d: show(f"{k[0]} {k[1]} {k[2]}d", both(d, k))
        for nm, hi in (("capped", CAP_), ("naked ok", CAP_ + NAK)):
            for how in ("pick", "avg"): r, pk = rollf(d, hi, how=how); show(f"ROLL {nm} {how} x{cm:g}", r); print("   ", pk) if how == "pick" and cm == 1 else None
        r = sum(both(d, ("lo", "STD", t)) for t in (14, 21, 28)) / 3; show(f"PLAIN LO 14/21/28 x{cm:g}", r); show(f"PLAIN +HI -PS14 x{cm:g}", r + both(d, ("hi", "-PS30/10", 14)))
