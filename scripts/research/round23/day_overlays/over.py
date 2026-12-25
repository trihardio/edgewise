"""What a day book adds to the finished round 23 account when it trades on the US margin that is still free that morning, after the Nasdaq day half has taken its share. Portfolio lab's simulator (base23.py), unchanged."""
import sys; from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).resolve().parent; D = H / "data"; sys.path.insert(0, str(H.parent / "portfolio"))
from base23 import *
import base23 as B
H = Path(__file__).resolve().parent; D = H / "data"
NEW = ["f_net", "l_net", "v_new", "t_new", "engineA", "desk_new"]
def free(R, cap, fc, fu, small=.5, day=1., qm=.30, night=False):
    """share of the US money whose margin is free each session, after the day half's full reserve"""
    out = []
    for y in range(2015, 2027):
        w, m = B.plain_alloc(R, max(y, 2022), [n for n in NEW], cap, fc, fu); u = used(w, m, "desk_new", small, True); u = u.reindex(pd.bdate_range("2015-01-01", "2026-12-31")).ffill().fillna(u["2022":].median()); out.append(1 - u[u.index.year == y] - (0 if night else day * qm))
    return pd.concat(out).clip(lower=0)
def margin(V, n, s1, s2, h=.5, size=1.):
    """book n as an overlay; s1, s2: its daily return on the US money at 1x and 2x costs, already sized"""
    R, R2, T, D_ = (z.copy() for z in V); M.PL[n] = "us"; M.G[n] = 0.; M.WHEN[n] = "now"; M.ALL[n] = (None, "us", 0, h, None, 0, None, "USD", "now"); M.NAMES.append(n) if n not in M.NAMES else 0; i = (R.index >= s1.index[0]) & (R.index <= END)
    for Z, s in ((R, s1), (R2, s2)): z = s.reindex(R.index); z[i] = z[i].fillna(0); Z[n] = z
    t = M.plan(R, [n]).loc[n].copy(); r = R.loc[:END, n].dropna(); mu = min(r.mean(), r["2022":].mean()) * 365; t["mean"], t["a"], t["b"] = mu, mu * t.years / (t.years + 2) * h, r.mean() * 365 - 1.75 * t.vol / t.years ** .5; t["plan"] = min(t.a, t.b); t["x2"] = (np.log1p(R.loc[:END, n]).mean() - np.log1p(R2.loc[:END, n]).mean()) * 365
    T.loc[n] = t.reindex(T.columns); D_[n] = M.dense(R, [n])[n]; OVER[n] = size; return R, R2, T, D_
def show(W, accs, books, rows=None, read="net", N=4000):
    """books: name -> function(free share by day) giving (r1, r2, h, size); each alone on top of the finished account"""
    for a in accs:
        cap, fc, fu = ACC[a]; K = KEEP[a] if read == "net" else 1.; OVER.clear(); V = put_day(*W, NEW, cap, fc, fu, moc=True); base = row(V, "base", NEW + ["dayh"], cap, fc, fu, read, K, N=N); print(f"{a}: finished account plan {base['plan']} bad {base['bad']} | 2x {base['plan2']} {base['bad2']}", flush=True)
        for k, fn in books.items():
            OVER.clear(); OVER["dayh"] = 1.; r1, r2, h = fn(W[0], cap, fc, fu); Z = margin(V, k, r1, r2, h); r = row(Z, k, NEW + ["dayh", k], cap, fc, fu, read, K, N=N); g = gain(r["x"], base["x"]); g2 = gain(r["x2"], base["x2"]); ad = add(r, base)
            o = dict(account=a, book=k, own_plan=round(100 * float(Z[2].loc[k, "plan"]), 2), own_mean22=round(100 * float(Z[2].loc[k, "mean"]), 2), x2cost=round(100 * float(Z[2].loc[k, "x2"]), 2), plan=r["plan"], bad=r["bad"], add=ad[0], lo=ad[1], hi=ad[2], add2=float(add(r, base, True)), gain=g["gain"], glo=g["glo"], ghi=g["ghi"], t=g["t"], gain2=g2["gain"]); print("  ", {k: (round(float(v), 2) if not isinstance(v, str) else v) for k, v in o.items() if k != "account"}, flush=True); rows is not None and rows.append(o)
