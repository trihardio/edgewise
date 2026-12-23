"""Map 2: market-wide foreign flow as a timer, and flow signals inside size groups (foreign favourites, mid, small)."""
import numpy as np, pandas as pd, panel, lib
m = panel.load(["O","C","close","traded","lock_up","value","val20","listed","fbuy","fsell","freq"]); val = m["value"].fillna(0); fb = (m["fbuy"]*m["close"]).fillna(0); fs = (m["fsell"]*m["close"]).fillna(0)
mc = m["listed"].ffill()*m["close"].ffill(); u = (m["val20"] >= 5e9) & m["traded"]
w = mc.where(u).shift(1); w = w.clip(upper=w.sum(axis=1)*.10, axis=0); ret = m["C"].pct_change(fill_method=None).clip(-.35,.35)
big = (ret*w).sum(axis=1)/w.where(ret.notna()).sum(axis=1); ew = m["mkt"]
N, T = (fb-fs).sum(axis=1), (fb+fs).sum(axis=1)
print("EW yearly", lib.stat(ew)); print("cap-weight yearly", lib.stat(big))
rows = []
for n in (1, 5, 10, 20, 60, 120):
    f = N.rolling(n).sum()/T.rolling(n).sum(); z = f.rolling(500, min_periods=120).rank(pct=True)
    for nm, r in (("cap", big), ("ew", ew)):
        nx = lambda k: (1+r).rolling(k).apply(np.prod, raw=True).shift(-k-1)-1
        for k in (5, 20):
            y = nx(k); rows.append(dict(n=n, idx=nm, k=k, corr=z.corr(y), lo=y[z<.2].mean()*100, mid=y[(z>=.2)&(z<=.8)].mean()*100, hi=y[z>.8].mean()*100, c1=z[:"2023-06"].corr(y[:"2023-06"]), c2=z["2023-07":].corr(y["2023-07":])))
print(pd.DataFrame(rows).round(2).to_string(index=False))
rk = mc.where(u).rank(axis=1, ascending=False); net = fb-fs
for g, a, b in (("big50", 0, 50), ("mid", 50, 150), ("small", 150, 999)):
    for n in (20, 60, 120):
        s = (net.rolling(n).sum()/val.rolling(n).sum()).where((rk>a)&(rk<=b)); lib.smap(m, s, f"{g} f{n}", q=5 if g!="big50" else 4, minval=5e9)
