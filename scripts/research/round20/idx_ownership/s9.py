"""Foreign tide as a market timer: thresholds x windows on four baskets, against the same gate shifted in time (1,000 circular shifts) and plain trend gates."""
import numpy as np, pandas as pd, panel, lib
m = panel.load(["O","C","close","adj","traded","lock_up","lock_dn","value","val20","listed","fbuy","fsell"]); val = m["value"].fillna(0); fb = (m["fbuy"]*m["close"]).fillna(0); fs = (m["fsell"]*m["close"]).fillna(0); net = fb-fs
N, T = net.sum(axis=1), (fb+fs).sum(axis=1); V = val.sum(axis=1); u = (m["val20"] >= 5e9) & m["traded"]; r = lambda s: s.where(u).rank(axis=1, pct=True); mc = m["listed"].ffill()*m["close"].ffill()
z = lambda n, L=500: (N.rolling(n).sum()/T.rolling(n).sum()).rolling(L, min_periods=120).rank(pct=True); b50 = ((m["C"] > m["C"].rolling(50).mean()) & u).sum(axis=1)/u.sum(axis=1); ew = (1+m["mkt"]).cumprod()
ret = m["C"].pct_change(fill_method=None).clip(-.35,.35); B = {"ew": m["mkt"], "big50": ret.where((mc.where(u).rank(axis=1, ascending=False) <= 50).shift(1).fillna(False).astype(bool)).mean(axis=1), "mom10": lib.book(m, r(m["C"]/m["C"].shift(120)-1), n=10, start="2020-08-03")[0], "f+m10": lib.book(m, r(net.rolling(120).sum()/val.rolling(120).sum())+r(m["C"]/m["C"].shift(120)-1), n=10, start="2020-08-03")[0]}
G = {f"z{n}>{q}": z(n) > q for n in (5, 10, 20, 40, 60) for q in (.5, .6, .7, .8)}; G.update({"z20/250>.7": z(20, 250) > .7, "z20/1000>.7": z(20, 1000) > .7, "raw20>0": N.rolling(20).sum() > 0, "b50>.5": b50 > .5, "ew>ma50": ew > ew.rolling(50).mean(), "ew>ma100": ew > ew.rolling(100).mean(), "f z20>.7 & b50": (z(20) > .7) & (b50 > .4)})
rng = np.random.default_rng(1); rows = []
def sh(x): return x.mean()/x.std()*244**.5
for bn, b in B.items():
    b = b[b.index >= "2020-08-03"].fillna(0)
    for gn, g in G.items():
        g = g.reindex(b.index).fillna(False).astype(float).values; p = np.r_[0, 0, g[:-2]]; c = np.abs(np.diff(np.r_[0, p]))*.006; x = pd.Series(b.values*p-c, b.index); nul = []
        for s in rng.integers(60, len(p)-60, 1000): q = np.roll(p, s); nul.append((lambda y: y.mean()/y.std()*244**.5)(b.values*q-np.abs(np.diff(np.r_[0, q]))*.006))
        q = lib.stat(x); rows.append(dict(b=bn, g=gn, on=round(p.mean(), 2), sw=int((c > 0).sum()), cagr=float(q["cagr"]), sh=float(q["sh"]), dd=float(q["dd"]), sh_a=round(sh(x[:"2023-06"]), 2), sh_b=round(sh(x["2023-07":]), 2), p=round(float(np.mean(np.array(nul) >= sh(x))), 3), hold=float(lib.stat(b)["sh"]))); lib.log("gate", f"{bn} {gn}", "circular shift test", str(rows[-1]))
d = pd.DataFrame(rows)
for bn in B: print(d[d.b == bn].drop(columns="b").to_string(index=False) if bn in ("ew", "f+m10") else d[d.b == bn][["g", "sh", "sh_a", "sh_b", "p"]].iloc[[2, 6, 10, 14, 18, 20, 23, 24, 26]].to_string(index=False))
