"""Whose buying leads the market? Market-wide net buying by holder type (KSEI, monthly) against the next month and next quarter, before and after 2020."""
import numpy as np, pandas as pd, panel, panel_long, lib, ksig, own
x = pd.read_parquet(panel.D/"own.parquet"); x["me"] = pd.to_datetime(x.file); x = x.drop_duplicates(["me","code"], keep="last"); p = lambda v: x.assign(v=v).pivot(index="me", columns="code", values="v").astype(float); num, px = p(x.num), p(x.price); sp = (num/num.shift(1)); sp = sp.where((sp > 1.9) | (sp < .6), 1); tot = p(x[own.T].sum(axis=1)); f = {}
for k in ksig.G:
    if k in ("SC","CP","RET","FFUND"): continue
    s = p(x[ksig.G[k]].sum(axis=1)); dv = (s-s.shift(1)*sp)*px; cap = (s*px).sum(axis=1)*.02; f[k] = dv.clip(upper=cap, lower=-cap, axis=0).sum(axis=1)/(s*px).sum(axis=1)
f = pd.DataFrame(f); f.index = f.index.to_period("M"); full = pd.period_range(f.index[0], f.index[-1], freq="M"); f = f.reindex(full)
mk = pd.concat([panel_long.load()["mkt"][:"2020-01-02"], pd.read_parquet(panel.D/"p_mkt.parquet").mkt["2020-01-03":]]); days = mk.index
def nxt(k): c = np.concatenate([[1], np.cumprod(1+mk.values)]); o = []; 
def nxt(k):
    c = np.concatenate([[1], np.cumprod(1+mk.values)]); o = {}
    for q in f.index:
        i = days.searchsorted((q+1).start_time)+1
        if i+k < len(c): o[q] = c[i+k]/c[i]-1
    return pd.Series(o)
y1, y3 = nxt(21), nxt(63); rows = []
for k in f:
    for n in (1, 2, 3, 6):
        z = f[k].rolling(n).mean().rolling(24, min_periods=12).rank(pct=True); r = dict(k=k, n=n)
        for nm, a, b in (("old", "2010", "2019-12"), ("new", "2020-01", "2027")):
            zz = z[a:b]; r[nm+"_n"] = int((zz.notna() & y1.reindex(zz.index).notna()).sum()); r[nm+"_c1"] = zz.corr(y1.reindex(zz.index)); r[nm+"_c3"] = zz.corr(y3.reindex(zz.index)); r[nm+"_hi"] = y1.reindex(zz.index)[zz > .6].mean()*100; r[nm+"_lo"] = y1.reindex(zz.index)[zz <= .6].mean()*100
        rows.append(r)
d = pd.DataFrame(rows).round(2); lib.log("map", "s13 holder type market timers", f"{len(d)} type x window", "see out/s13.txt"); print(d.to_string(index=False))
