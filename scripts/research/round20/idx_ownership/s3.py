"""Foreign tide: does market-wide foreign flow time a tradable basket better than plain trend? Baskets are real books with costs."""
import numpy as np, pandas as pd, panel, lib
m = panel.load(["O","C","close","adj","traded","lock_up","lock_dn","value","val20","listed","fbuy","fsell","freq","ret"]); val = m["value"].fillna(0); fb = (m["fbuy"]*m["close"]).fillna(0); fs = (m["fsell"]*m["close"]).fillna(0)
N, T = (fb-fs).sum(axis=1), (fb+fs).sum(axis=1); z = lambda n: (N.rolling(n).sum()/T.rolling(n).sum()).rolling(500, min_periods=120).rank(pct=True)
u = (m["val20"] >= 5e9) & m["traded"]; b50 = ((m["C"] > m["C"].rolling(50).mean()) & u).sum(axis=1)/u.sum(axis=1); ewi = (1+m["mkt"]).cumprod()
G = {"none": None, "z20>.5": z(20) > .5, "z20>.7": z(20) > .7, "z10>.5": z(10) > .5, "b50>.45": b50 > .45, "ew>ma50": ewi > ewi.rolling(50).mean(), "z20&b50": (z(20) > .5) & (b50 > .45), "z20|b50": (z(20) > .5) | (b50 > .45)}
net = fb-fs; f120 = net.rolling(120).sum()/val.rolling(120).sum(); mom = m["C"]/m["C"].shift(120)-1; fsh = (fb+fs).rolling(60).sum()/2/val.rolling(60).sum(); hi = m["C"]/m["C"].rolling(250, min_periods=120).max()
r = lambda s: s.where(u).rank(axis=1, pct=True)
S = {"f120": f120, "mom120": mom, "f120+mom": r(f120)+r(mom), "f120|fsh>.2": f120.where(fsh > .2), "mom|fsh>.2": mom.where(fsh > .2), "hi250|f20>0": hi.where(net.rolling(20).sum() > 0)}
rows = []
for sn, s in S.items():
    for gn, g in G.items():
        x, t, to = lib.book(m, s, n=10, every=20, gate=g, start="2020-08-03"); q = lib.stat(x); rows.append(dict(s=sn, g=gn, cagr=q["cagr"], sh=q["sh"], dd=q["dd"], to=round(to, 1), n=len(t), exp=np.nan, **{str(k): v for k, v in q["yr"].items()}))
print(pd.DataFrame(rows).drop(columns="exp").to_string(index=False))
