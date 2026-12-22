"""Route 1 versions: pullback in a leader, gate open, exits from quick to patient. Usage: r1.py <universe>"""
from sig import *
m, f, P = setup(); U, k, g = facts(m, f, P); un = sys.argv[1]; L = leaders(f, U[un]); m5 = (m["Cf"] > ma(m, 5)).to_numpy()
EX = {"sma5,sl3,T10": dict(exitm=m5, sl_atr=3, T=10), "tp1,sl4,T20": dict(tp_atr=1, sl_atr=4, T=20), "tp1.5,sl5,T30": dict(tp_atr=1.5, sl_atr=5, T=30), "tp2,sl5,T40": dict(tp_atr=2, sl_atr=5, T=40), "tp3,sl5,T60": dict(tp_atr=3, sl_atr=5, T=60)}
rows = []
for ln in ("m63t20", "m252t20", "hi90"):
    for pn in ("dn3", "dn4", "d2atr", "rsi2"):
        for gn in ("bull", "br50"):
            S = (L[ln] & k[pn]).to_numpy() & g[gn][:, None]
            for en, e in EX.items(): rows.append(line(f"R1 {un} {ln} {pn} {gn} {en}", P, S, **e)[0])
q = pd.DataFrame(rows); q.to_csv(f"out/r1_{un}.csv", index=False)
print("versions", len(q), "| pass odd+even floor:", ((q.win_o >= 60) & (q.net_o > 0) & (q.win_e >= 60) & (q.net_e > 0) & (q.yr >= 25)).sum())
print(q.groupby(q.name.str.split().str[-1])[["yr", "win", "be", "net", "net2x", "net_o", "net_e", "days"]].median().round(2).to_string())
show(q[(q.win >= 58)].sort_values("net", ascending=False).head(22).to_dict("records"))
