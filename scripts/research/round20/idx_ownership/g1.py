"""Grid of real books for the rolling chain: stock rank x foreign-tide or trend gate x size. Usage: g1.py part parts. Saves daily returns at 1x and 2x cost."""
import sys, itertools, numpy as np, pandas as pd, panel, lib
part, parts = int(sys.argv[1]), int(sys.argv[2])
m = panel.load(["O","C","close","adj","traded","lock_up","lock_dn","value","val20","fbuy","fsell"]); val = m["value"].fillna(0); fb = (m["fbuy"]*m["close"]).fillna(0); fs = (m["fsell"]*m["close"]).fillna(0); net = fb-fs
N, T = net.sum(axis=1), (fb+fs).sum(axis=1); u = (m["val20"] >= 5e9) & m["traded"]; r = lambda s: s.where(u).rank(axis=1, pct=True); C = m["C"]
z = lambda n, L=500: (N.rolling(n).sum()/T.rolling(n).sum()).rolling(L, min_periods=120).rank(pct=True); b50 = ((C > C.rolling(50).mean()) & u).sum(axis=1)/u.sum(axis=1); ew = (1+m["mkt"]).cumprod()
mom = lambda n: r(C/C.shift(n)-1); f = lambda n: r(net.rolling(n).sum()/val.rolling(n).sum())
S = {"mom60": lambda: mom(60), "mom120": lambda: mom(120), "f60+m60": lambda: f(60)+mom(60), "f120+m60": lambda: f(120)+mom(60), "f120+m120": lambda: f(120)+mom(120), "f180+m60": lambda: f(180)+mom(60), "f120xm120": lambda: f(120)*mom(120), "f120": lambda: f(120), "hi250": lambda: C/C.rolling(250, min_periods=120).max()}
G = {"none": None, **{f"z{n}>{q}": z(n) > q for n in (10, 20, 40, 60) for q in (.5, .6, .7)}, "ew>ma50": ew > ew.rolling(50).mean(), "ew>ma100": ew > ew.rolling(100).mean(), "b50>.45": b50 > .45}
job = list(itertools.product(S, G, (5, 10, 15)))[part::parts]; R, rows, sc = {}, [], {}
for s, g, n in job:
    if s not in sc: sc = {s: S[s]()}
    for c in (1.0, 2.0): R[f"{s}|{g}|{n}|{c:.0f}"] = lib.run(m, sc[s], f"g1 {s}|{g}|{n}|{c:.0f}", rows, n=n, every=20, start="2020-08-03", gate=G[g], cost=c)
pd.DataFrame(R).astype("float32").to_parquet(panel.D / f"g1_{part}.parquet"); print(part, len(job))
