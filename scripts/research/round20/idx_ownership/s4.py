"""Neighbourhood of 'foreign accumulation + momentum': is it a plateau or a spike? Also plain momentum with other partners, so the flow leg has to earn its place."""
import numpy as np, pandas as pd, panel, lib, sys
m = panel.load(["O","C","close","adj","traded","lock_up","lock_dn","value","val20","listed","fbuy","fsell","freq"]); val = m["value"].fillna(0); fb = (m["fbuy"]*m["close"]).fillna(0); fs = (m["fsell"]*m["close"]).fillna(0); net = fb-fs
u = (m["val20"] >= 5e9) & m["traded"]; r = lambda s: s.where(u).rank(axis=1, pct=True); rows = []
def go(name, s, **k):
    k = {**dict(n=10, every=20, start="2020-08-03"), **k}; x, t, to = lib.book(m, s, **k); q = lib.stat(x); rows.append(dict(name=name, cagr=float(q["cagr"]), sh=float(q["sh"]), dd=float(q["dd"]), to=round(to, 1), n=len(t), **{str(a)[2:]: b for a, b in q["yr"].items()})); return x
F = {n: r(net.rolling(n).sum()/val.rolling(n).sum()) for n in (20, 60, 90, 120, 180, 240)}; M = {n: r(m["C"]/m["C"].shift(n)-1) for n in (40, 60, 90, 120, 180, 240)}
for a in (60, 120, 180, 240):
    for b in (60, 120, 180, 240): go(f"f{a}+m{b}", F[a]+M[b])
for o in (5, 10, 15): go(f"f120+m120 off{o}", F[120]+M[120], off=o)
for n in (5, 20): go(f"f120+m120 n{n}", F[120]+M[120], n=n)
for v in (2e9, 1e10, 2e10): go(f"f120+m120 v{v/1e9:.0f}", F[120]+M[120], minval=v)
rng = np.random.default_rng(0); 
for i in range(4): go(f"rnd+m120 {i}", M[120]+pd.DataFrame(rng.random(u.shape), u.index, u.columns).iloc[::1].rolling(120).mean().rank(axis=1, pct=True))
vol = -r(m["C"].pct_change(fill_method=None).rolling(60).std()); go("lowvol+m120", vol+M[120]); go("-f120+m120", -F[120]+M[120])
print(pd.DataFrame(rows).to_string(index=False))
