"""What a jump out of calm would cost, and whether a hedge with mid-term VIX futures (VIXM, long) or short S&P buys the tail back cheaply. Long VIXM only while the gate is on."""
from calm import *
import book as K
G = pd.read_csv(H / "data/weight.csv", index_col=0, parse_dates=True).weight; y = pd.read_parquet(H / "data/volpx.parquet"); m = y[y.t == "VIXM"]["Adj Close"].pct_change().reindex(P.index); rf = P.rf.loc["2011":]
h = G.reindex(P.index).fillna(0).shift(2); base = K.etf(G, .5).loc["2011":]; top = P.vx.loc["2011":].nlargest(12).index
print("VIXM on the 12 worst days, share of the front-month jump:", [(f"{d:%y-%m-%d}", round(P.vx[d], 2), round(m[d], 2)) for d in top]); big = {}
for k in (0, .5, 1., 1.5, 2.):
    x = base + (h * .5 * k * (m - P.rf) - (h * .5 * k).diff().abs() * .0005).loc["2011":].fillna(0); j = -.96 * .5 + .5 * k * m["2018-02-05"]
    print(f"VIXM hedge {k} per unit short: CAGR {K.cag(x):.1f} Sharpe {sr(x - rf):.2f} 2019+ {sr((x - rf)['2019':]):.2f} dd {st(x)['dd']} worst {x.min()*100:.1f} | 5 Feb 2018 replayed at full weight {j*100:.0f}%")
for k in (1., 2.):
    x = base + (-h * .5 * k * (P.spx - P.rf) - (h * .5 * k).diff().abs() * .0005).loc["2011":].fillna(0); print(f"S&P short {k} per unit: CAGR {K.cag(x):.1f} Sharpe {sr(x - rf):.2f} 2019+ {sr((x - rf)['2019':]):.2f} dd {st(x)['dd']} worst {x.min()*100:.1f} | replay {(-.48 - .5 * k * P.spx['2018-02-05'])*100:.0f}%")
for z in (.1, .25, .5): 
    r = K.etf(G, z); big[z] = r
    for n in (1, 2): print(f"size {z}: add {n} full-weight jump(s) of +96% to the 17 years: CAGR {((1 + r).prod() * (1 - .96 * z) ** n) ** (252 / len(r)) * 100 - 100:.1f} (T-bills {K.cag(P.rf.loc['2010':]):.1f})")
# how often does VIX jump out of this corner? all days since 1990 with VIX rank < .5 and sector or industry correlation rank > .3
kc = pct(P.RC21); c = (RV["mix"] < .5) & (kc > .3); dv = P.VIX.pct_change().shift(-1)
for a, b in (("1991", "2005"), ("2006", "2026")): z = dv.loc[a:b]; q = c.loc[a:b]; print(a, b, "chance of a VIX jump over 25% next day: in the corner", round((z[q] > .25).mean() * 100, 2), "% of", int(q.sum()), "days; other days", round((z[~q] > .25).mean() * 100, 2), "%; biggest in the corner", (z[q].nlargest(4) * 100).round(0).to_dict())
