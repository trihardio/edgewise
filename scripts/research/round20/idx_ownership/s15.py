"""Shares sitting in securities companies' own accounts (margin and repo stock): does a high or rising share warn of a fall? KSEI monthly, both eras, absolute levels."""
import numpy as np, pandas as pd, panel, panel_long, lib, ksig
W = ksig.frac(); s = W["LSC"]; d1 = s-s.shift(1); d3 = s-s.shift(3)
for nm, m, mv, a, b in (("old", panel_long.load(), 2e9, "2010", "2020-01-02"), ("new", panel.load(["O","C","close","traded","lock_up","val20"]), 5e9, "2020-02", "2027")):
    days = m["C"].index; u = (m["val20"] >= mv) & m["traded"]; 
    for k in (20, 60):
        f = lib.fwd(m, k).clip(-.9, 3).where(u)
        for lab, cond in {"broker share >5%": s > .05, ">10%": s > .10, ">20%": s > .2, "up >1pt in a month": d1 > .01, "up >3pt": d1 > .03, "down >1pt": d1 < -.01, "down >3pt": d1 < -.03, "up >3pt in 3m": d3 > .03, ">10% and falling": (s.shift(1) > .1) & (d1 < 0)}.items():
            c = ksig.at(cond.where(s.notna()).astype(float), days); c = c[(c.index >= a) & (c.index < b)].reindex(columns=f.columns); x = f.reindex(c.index); x = x.sub(x.mean(axis=1), axis=0).where(c == 1); mm = x.mean(axis=1).dropna(); bl = mm.groupby(np.arange(len(mm))//max(1, k//20)).mean()
            print(nm, k, f"{lab:22s} n {int(x.notna().sum().sum()):5d} months {len(mm):3d} excess {mm.mean()*100:+.1f}% median stock {np.nanmedian(x.values)*100:+.1f}% t {bl.mean()/bl.std()*len(bl)**.5:.1f}"); lib.log("event", f"s15 {nm} {lab} k{k}", "KSEI broker accounts", f"{mm.mean()*100:.1f}%")
