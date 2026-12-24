"""Two more tries on the calm book, both logged as trials: realised volatility allowed as the second key, and size cut when the futures curve is flat."""
from final import *
for n, x in (("RV21", P.rv21), ("RV63", (P.spx ** 2).rolling(63).mean())):
    for w in WIN: RC[(n, w)] = rk(x, w)
for w in WIN: RC[("mean6", w)] = (sum(RC[(c, w)] for c in C) + RC[("RV21", w)] + RC[("RV63", w)]) / 6
rf = P.rf.loc["2010":]
def line(n, r): print(f"{n:46s} CAGR {K.cag(r):.1f} Sharpe {sr(r - rf):.2f} | 2019+ {K.cag(r['2019':]):.1f} / {sr((r - rf)['2019':]):.2f} | dd {st(r)['dd']} worst {r.min()*100:.1f}")
for nm, ms in (("base (4 correlations and their mean)", C + ("mean4",)), ("plus realised vol as a key", C + ("mean4", "RV21", "RV63", "mean6")), ("realised vol only", ("RV21", "RV63"))):
    v = versions(ms); G, pk = weights(*v); line(f"{nm}, {len(v[0])}", K.etf(G, .5))
    if ms[-1] == "mean4": B0 = G
curve = (P.f2 / P.f1 - 1)
for lo in (0, .02, .04): line(f"base, only while the futures curve rises > {lo:.0%}", K.etf(B0 * (curve.reindex(B0.index).ffill() > lo), .5))
v21 = P.vx.rolling(21).std().reindex(B0.index).ffill() * 1587; line("base, sized to 35% futures volatility / own", K.etf((B0 * (60 / v21).clip(.3, 1.5)), .5))
