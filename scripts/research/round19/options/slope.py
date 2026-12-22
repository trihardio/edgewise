"""Second signal: slope of the IV term structure (7-day / 35-day at-the-money IV from Thursday's trades, so known before Friday's entry).
Books on DVOL level, slope, or their average; rolling choice includes the signal. python slope.py [cost multiplier]"""
from final import *
cm = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
def slope(c):
    C = coin(c); o = pd.read_parquet(H / f"data/smile_{c}.parquet"); o = o[(o.kind == "m") & (o.tau >= 3) & (o.tau <= 100)]; r = {}
    for d, g in o.groupby("day"):
        if len(g) > 1 and g.tau.max() >= 14: g = g.sort_values("tau"); r[d] = np.interp(7, g.tau, g.a) / np.interp(35, g.tau, g.a)
    s = pd.Series(r).reindex(range(len(C.ix))); s.index = C.ix; return s.ffill(limit=3).shift(1)     # yesterday's trades
ix = SG["BTC"].index; FR = np.where((ix.dayofweek == 4) & (ix >= "2019-07-01"))[0]; HIF = CAP_ + [("-P25", 14)]
KEY = [("lo", *k) for k in LO + [("C10", 28), ("C25", 14), ("C25", 28)]] + [("hi", *k) for k in HIF]
M = {(c, k): np.array([series(c, [i], k[2], STR[k[1]], False, "T", hm=cm, fm=cm)[0].to_numpy(np.float32) for i in FR]) for c in ("BTC", "ETH") for k in KEY}
W = {}
for c in SG:
    s = slope(c); q = (s.rolling(365, min_periods=90).rank(pct=True).fillna(s.rolling(180, min_periods=60).rank(pct=True)) + s.rolling(180, min_periods=60).rank(pct=True)) / 2; W[c] = dict(dvol=P(SG[c]).to_numpy()[FR], slope=q.to_numpy()[FR]); W[c]["both"] = np.nanmean([W[c]["dvol"], W[c]["slope"]], axis=0)
LOK = [k for k in KEY if k[0] == "lo" and k[1][0] == "S"]; CK = [k for k in KEY if k[0] == "lo" and k[1][0] == "C"]; HK = [k for k in KEY if k[0] == "hi" and k[1] != "-P25"]
def book_w(k, W, sg):
    return .5 * sum(np.nan_to_num(np.clip(2 * (.75 - W[c][sg]), 0, 1) if k[0] == "lo" else np.clip(2 * (W[c][sg] - .25), 0, 1)).astype(np.float32) @ M[c, k] for c in W)
def allx(W, sgs=("dvol", "slope", "both"), keys=None): return pd.DataFrame({(sg, *k): book_w(k, W, sg) for sg in sgs for k in keys or KEY}, index=ix).pipe(lambda d: d.set_axis(d.columns.to_flat_index(), axis=1))["2019-07":"2026-12-21"]
def rl(X, how, L, Hh, first=2021):
    o = []; pk = {}
    for y in range(first, 2027):
        s = X.loc[:str(y - 1)]; s = s.mean() / (s.std() + 1e-9); n = X.loc[str(y)]; l = [k for k in X if k[1:] in L]; h = [k for k in X if k[1:] in Hh]
        if how == "pick": o.append(n[s[l].idxmax()] + (n[s[h].idxmax()] * (s[h].max() > 0) if h else 0)); pk[y] = (s[l].idxmax(), s[h].idxmax() if h else None)
        else: o.append(n[[k for k in l if s[k] > 0] or l].mean(axis=1) + (n[[k for k in h if s[k] > 0]].mean(axis=1) if h and (s[h] > 0).any() else 0))
    return pd.concat(o), pk
if __name__ == "__main__":
    X = allx(W); print("corr of the two signals", {c: round(float(pd.Series(W[c]["dvol"]).corr(pd.Series(W[c]["slope"]))), 2) for c in W}, "coverage", {c: round(float(np.isfinite(W[c]["slope"]).mean()), 2) for c in W})
    for k in (("lo", "STD", 7), ("lo", "STD", 14), ("lo", "STD", 28), ("lo", "C10", 28), ("lo", "C25", 14), ("hi", "-PS30/10", 14), ("hi", "IB50/10", 7), ("hi", "-P25", 14)):
        for sg in ("dvol", "slope", "both"): show(f"x{cm:g} {sg} {k[1]} {k[2]}", X[(sg, *k)])
    for sg in (("dvol",), ("slope",), ("both",), ("dvol", "slope", "both")):
        Y = X[[k for k in X if k[0] in sg]]
        for how in ("pick", "avg"): r, pk = rl(Y, how, LOK, HK); show(f"x{cm:g} ROLL {'+'.join(sg)[:16]} {how}", r)
    print(pk or rl(X, "pick", LOK, HK)[1]); r, _ = rl(X, "avg", CK, []); show(f"x{cm:g} ROLL calls only avg", r)
    pickle.dump(X, open(H / f"data/SX_{cm:g}.pkl", "wb"))
