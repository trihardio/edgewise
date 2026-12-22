"""Check the simulator on plain facts and against the 52-week lab's leaders rule, then map the first model scores."""
from bk import *; import glob, time
from model import px
p = px(); L = pd.read_parquet(D / "long.parquet", columns=["i", "j", "smooth", "hi250", "ma50", "ma100", "ma200", "mom5", "val20"]); a, b = p["idx"].searchsorted(pd.Timestamp("2011-01-01")), len(p["idx"]); G = gates(p); ex = trails(p)
t0 = time.time(); S = wide(p, L, L.smooth)
for n, kw in {"smooth monthly keep2.5": dict(every=21), "smooth trail br40": dict(exit=ex, gate=G["br40"], minpct=.9)}.items(): r, T, inv, tu = sim(p, S, a, b, full=True, **kw); print(n, met(r), years(r), "inv %.2f turn %.1f n %d" % (inv.mean(), tu, len(T)), f"{time.time()-t0:.0f}s")
r = sim(p, np.where(np.isfinite(S), 0., np.nan), a, b, exit=ex, gate=G["br40"], seed=1); print("random trail", met(r))
