"""Every liquid coin-day whose order-book premium went past 1.5% (either way) inside an hour. Usage: pick_all.py design|sealed"""
import sys
import numpy as np
import pandas as pd
from common import H, Panel, roll_med_daily

mode = sys.argv[1]
P = Panel(mode, "pc sc pq sq" + (" prh" if mode == "design" else ""))
lo = np.load(H / f"cache/plow_{mode}.npz")["lo"]
n = len(P.idx) // 24 * 24
liq = (np.nan_to_num(roll_med_daily(P.pq)) >= 5e6) & (np.nan_to_num(roll_med_daily(P.sq)) >= 1e6) & np.isfinite(P.pc / P.sc)
f = lambda m: (m & liq)[:n].reshape(-1, 24, m.shape[1]).any(1)  # noqa: E731
lw = f(lo < -.015)
hi = f(P.prh > .015) if mode == "design" else np.zeros_like(lw)          # the finalists only need the crash side
t, j = np.nonzero(hi | lw)
pd.DataFrame(dict(sym=P.syms[j], day=P.idx[::24][t].strftime("%Y-%m-%d"), hi=hi[t, j], lo=lw[t, j])).to_csv(H / f"all1m_{mode}.csv", index=False)
print(len(t), "coin-days", hi.sum(), lw.sum())
