"""US series from one simulator (review_us_desk/desk.py, my patch): Filing Drift with all 54 versions and the US Desk, both as an account that starts at $100,000 in 2016 and grows. Patch: a cheaper sale in the closing auction
(a quarter of the half-spread when all versions together sell under a quarter of the usual auction, 6.9% of the stock's daily money, else the whole), TWM bought with cash instead of the IWM short, and the money in use at the open of every day."""
import sys; sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np, pandas as pd
P = Path(__file__).resolve().parent; RD = P.parent / "review_us_desk"; sys.path.insert(0, str(RD))
import desk; src = (RD / "desk.py").read_text(encoding="utf-8")
def sub(a, b):
    global src
    assert src.count(a) == 1, (a, src.count(a)); src = src.replace(a, b)
sub("eng=0.,EW=None):", "eng=0.,EW=None,auc=False,twm=None,rec=None):")
sub("            for x in vs:\n", "            f=1. if not auc else (.25 if sum(eq/(54*Vn[x]) for x in vs)/3*size*(1 if grow else 1/eq)<=.25*.069*np.nan_to_num(fd['dv20'].values[q]) else 1.)\n            for x in vs:\n")          # a third of the versions leaves on the same day
sub("nk.append(hc[q])", "nk.append((a['hsc'][q]*f+.0005)*cost)")
sub("        if old: V[:old]*=1+RR[t,C[:old]]\n", "        if rec is not None: rec['lots'][t]=V.sum()/eq; rec['hedge'][t]=sh/eq; rec['report'][t]=mm[t]; rec['session'][t]=sum(v for _,v in sesv)/eq; rec['cash'][t]=cash/eq\n        if old: V[:old]*=1+RR[t,C[:old]]\n")
sub("cash-=sh*iwm[t]+sh*.015/252; sh*=1+iwm[t]", "cash+=(-sh*iwm[t]-sh*.015/252) if twm is None else sh/2*(twm[t]-TB[t]); sh*=1+(iwm[t] if twm is None else twm[t])")
sub("cash-=abs(new-sh)*.0005*cost; sh=new", "cash-=abs(new-sh)*.0005*cost*(1 if twm is None else .5); sh=new")
sub("e3=cash+V.sum()+sum(v for _,v in sesv)+ev_.sum(); ret[t]=e3/eq-1", "e3=cash+V.sum()+sum(v for _,v in sesv)+ev_.sum(); ret[t]=e3/eq-1\n        if rec is not None: rec['bought'][t]=sum(v for _,v in sesv)/e3")
sub("        if nv: V=np.r_[V,nv]", "        if nv and rec is not None: rec['orders'][t]+=len(set(nc))\n        if nv: V=np.r_[V,nv]")
sub("        if out.any():\n", "        if out.any() and rec is not None: rec['orders'][t]+=len(set(C[out]))\n        if out.any():\n")
sub("ntr[0]+=(w>0).sum(); ", "ntr[0]+=(w>0).sum(); 0 if rec is None else rec['orders'].__setitem__(t,rec['orders'][t]+2*(w>0).sum()); ")
sub("cash-=w.sum(); ntr[1]+=(w>0).sum()", "cash-=w.sum(); ntr[1]+=(w>0).sum(); 0 if rec is None else rec['orders'].__setitem__(t,rec['orders'][t]+2*(w>0).sum())")
exec(compile(src, "desk23", "exec"), desk.__dict__)
from r6 import *
s16 = int(np.searchsorted(days, np.datetime64("2016-01-01"))); n = pd.read_parquet(P.parents[1] / "round21/etf_flows/data/nav.parquet"); n = n[n.s == "TWM"].copy(); n["d"] = n.d.values.astype("datetime64[D]"); v = n.drop_duplicates("d").set_index("d").nav.reindex(days).ffill().values
tw = np.nan_to_num(np.r_[0, v[1:] / v[:-1] - 1]); tw = np.where(np.abs(tw + 2 * iwm) > .04, -2 * iwm, tw); fd, rd, se = pack(); out, REC = {}, {}
old = np.load(RD / "data/r7.npz"); m = (yr >= 2016) & (days <= np.datetime64("2026-12-21")); kw = dict(hedge=HL, grow=True, s0=s16)
for c in (1, 2):
    k = kw | dict(cost=float(c)); f = lambda *a, **q: desk.run(*a, **(k | q))
    new = dict(auc=True, twm=tw, mg=(1., .5, .5)); rec = {q: np.zeros(T) for q in ("lots", "hedge", "report", "session", "cash", "bought", "orders")}; r2 = {q: np.zeros(T) for q in rec}
    out[f"fd_old_{c}"] = f(fd); out[f"fd_new_{c}"] = f(fd, **new, rec=r2); out[f"desk_{c}"] = f(fd, rd, se); out[f"desk_new_{c}"] = f(fd, rd, se, **new, rec=rec); out[f"desk_nosess_{c}"] = f(fd, rd, **new)
    out[f"desk_auc_{c}"] = f(fd, rd, se, auc=True); out[f"desk_twm_{c}"] = f(fd, rd, se, twm=tw, mg=(1., .5, .5))
    for q in ("fd_old", "fd_new", "desk", "desk_auc", "desk_twm", "desk_new", "desk_nosess"): st(f"{q} x{c}", out[f"{q}_{c}"])
    diff("desk_new over fd_old", out[f"desk_new_{c}"], out[f"fd_old_{c}"]); diff("desk_new over desk", out[f"desk_new_{c}"], out[f"desk_{c}"])
    if c == 1: print("same as the reviewer's growing desk:", np.abs(out["desk_1"] - old["grow"])[m].max()); pd.DataFrame(rec | {"fd_" + q: x for q, x in r2.items()}, pd.DatetimeIndex(days.astype("datetime64[ns]")))[m].to_parquet(P / "data/us_use.parquet")
pd.DataFrame(out, pd.DatetimeIndex(days.astype("datetime64[ns]")))[m].to_parquet(P / "data/us.parquet")
