"""Hand-built checks of lib.short_trade: known answers on synthetic bars."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib


def coin(o, h, l, c, fund=None, start="2023-01-01"):
    idx = pd.date_range(start, periods=len(o), freq="h", tz="UTC", name="time")
    b = pd.DataFrame(dict(open=o, high=h, low=l, close=c, quote_volume=1.0), index=idx)
    return lib.Coin("TEST", b, fund), idx


# 30 flat bars at 100 (true range 2 each: high 101, low 99) -> ATR24 = 2, stop = entry open + 4
n = 60
o = np.full(n, 100.0); h = o + 1; l = o - 1; c = o.copy()
# entry bar 30 opens at 100, price walks down to close 90 at bar 33 (hold 4 h = bars 30..33)
c[30:34] = [98, 96, 93, 90]; o[31:34] = c[30:33]; h[30:34] = np.maximum(o[30:34], c[30:34]) + 0.5; l[30:34] = c[30:34] - 0.5
cn, idx = coin(o, h, l, c)
t_ann = idx[29] + pd.Timedelta(minutes=58)          # announced 00:58 into bar 29 -> entry must be bar 31? check rule
assert lib.entry_hour(idx[29] + pd.Timedelta(minutes=10)) == idx[30]
assert lib.entry_hour(idx[29] + pd.Timedelta(minutes=56)) == idx[31]   # 55 min + 5 > bar 30 start
t_ann = idx[29] + pd.Timedelta(minutes=10)
assert abs(cn.atr24(t_ann) - 2.0) < 1e-12
r = lib.short_trade(cn, t_ann, idx[30], 4, stop=True, k=1.0)
ent, ext = 100 * (1 - 0.003), 90 * (1 + 0.003)
want = 1 - ext / ent - 0.0005 - 0.0005 * ext / ent - 0.0001 * 4 / 8   # no funding file: 0.01%/8h against
assert r["reason"] == "time" and abs(r["ret"] - want) < 1e-12, (r, want)
assert abs(r["R"] - want / 0.04) < 1e-9
# stop: bar 31 spikes to 105 (stop 104) -> fill at 104 + slippage
h2 = h.copy(); h2[31] = 105
cn2, _ = coin(o, h2, l, c)
r2 = lib.short_trade(cn2, t_ann, idx[30], 4, stop=True)
want2 = 1 - 104 * 1.003 / ent - 0.0005 - 0.0005 * 104 * 1.003 / ent - 0.0001 / 8
assert r2["reason"] == "stop" and abs(r2["ret"] - want2) < 1e-12 and r2["held_h"] == 1.0, r2
# gap through the stop: bar 31 opens at 106 -> fill at the open
o3 = o.copy(); o3[31] = 106; h3 = h.copy(); h3[31] = 107
cn3, _ = coin(o3, h3, l, c)
r3 = lib.short_trade(cn3, t_ann, idx[30], 4, stop=True)
assert r3["reason"] == "stop_gap" and abs(r3["exit_px"] - 106) < 1e-12
# no stop: same spike is ignored
r4 = lib.short_trade(cn2, t_ann, idx[30], 4, stop=False)
assert r4["reason"] == "time" and abs(r4["ret"] - want) < 1e-12
# funding: +0.1% settled at bar 32 open -> short receives 0.001 * open32/ent; 2x costs do not scale received funding
f = pd.Series([0.001, -0.002], index=[idx[32], idx[33]])
cn5, _ = coin(o, h, l, c, fund=f)
r5 = lib.short_trade(cn5, t_ann, idx[30], 4, stop=False, k=1.0)
fund = 0.001 * o[32] / ent - 0.002 * o[33] / ent
assert abs(r5["fund"] - fund) < 1e-12, (r5["fund"], fund)
r6 = lib.short_trade(cn5, t_ann, idx[30], 4, stop=False, k=2.0)
ent2 = 100 * (1 - 0.006)
assert abs(r6["fund"] - (0.001 * o[32] / ent2 - 2 * 0.002 * o[33] / ent2)) < 1e-12
# perp stops trading: bars after 31 removed (gap > 24 h) -> exit at bar 31 close, reason halted
b = pd.DataFrame(dict(open=o, high=h, low=l, close=c, quote_volume=1.0), index=idx).drop(idx[32:59])
cn7 = lib.Coin("TEST", b, None)
r7 = lib.short_trade(cn7, t_ann, idx[30], 4, stop=False)
assert r7["reason"] == "halted" and r7["exit_px"] == c[31], r7
print("test_sim: all checks passed")
