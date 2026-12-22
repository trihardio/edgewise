"""How often the order-book premium (Binance premium index, hourly low and high) goes past a level inside the hour, against the hourly close. Writes cache/plow_<mode>.npz"""
import sys
import numpy as np
import pandas as pd
from common import H, Panel, roll_med_daily

mode = sys.argv[1]
P = Panel(mode, "pc sc pq sq prh" if mode == "design" else "pc")
BV = H.parents[3] / "data/cache/binance_vision/premium_1h"
lo = np.full(P.pc.shape, np.nan, np.float32)
for j, s in enumerate(P.syms):
    f = BV / f"{s}.parquet"
    if f.exists():
        d = pd.read_parquet(f, columns=["p_low"])
        d.index = pd.DatetimeIndex(d.index).as_unit("ns")
        lo[:, j] = d.p_low[~d.index.duplicated()].reindex(P.idx).to_numpy()
np.savez(H / f"cache/plow_{mode}.npz", lo=lo)
if mode == "sealed":
    raise SystemExit("saved")
g = P.pc / P.sc - 1
liq = (np.nan_to_num(roll_med_daily(P.pq)) >= 5e6) & (np.nan_to_num(roll_med_daily(P.sq)) >= 1e6) & np.isfinite(g)
print("liquid coin-years", round(liq.sum() / 8766, 1))
for x in (.005, .0075, .01, .015, .02, .03, .05):
    a, b, c, d = lo < -x, g < -x, P.prh > x, g > x
    day = lambda m: (m & liq)[: len(m) // 24 * 24].reshape(-1, 24, m.shape[1]).any(1).sum()  # noqa: E731
    print(f"{x*100:.2f}%  below: hours low {int((a & liq).sum())} close {int((b & liq).sum())} coin-days low {day(a)} close {day(b)} | above: hours high {int((c & liq).sum())} close {int((d & liq).sum())} coin-days high {day(c)} close {day(d)}")
