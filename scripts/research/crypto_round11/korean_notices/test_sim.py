"""Self-test of knlib.short: hand-computed trades (fees, slippage, funding, stop, liquidation, leak) and identity
with round 10's lib.short_trade on real design bars. Run: .venv/bin/python test_sim.py"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import knlib as L  # noqa: E402

r10 = L.r10


def coin(o, h, l, c, fund=None):
    idx = pd.date_range("2023-01-01", periods=len(o), freq="h", tz="UTC", name="time")
    b = pd.DataFrame(dict(open=o, high=h, low=l, close=c, quote_volume=1.0), index=idx)
    return L.Coin("TEST", b, fund), idx


n = 60
o = np.full(n, 100.0); h = o + 1; l = o - 1; c = o.copy()
c[30:34] = [98, 96, 93, 90]; o[31:34] = c[30:33]; h[30:34] = np.maximum(o[30:34], c[30:34]) + 0.5; l[30:34] = c[30:34] - 0.5
cn, idx = coin(o, h, l, c)
t_ann = idx[29] + pd.Timedelta(minutes=10)
assert L.entry_hour(t_ann) == idx[30]

# 1. plain trade, 30 bps slippage, 2ATR stop not hit (ATR24 = 2, stop 104)
r = L.short(cn, t_ann, idx[30], 4, "atr", 0.003)
ent, ext = 100 * 0.997, 90 * 1.003
want = 1 - ext / ent - 0.0005 - 0.0005 * ext / ent - 0.0001 * 4 / 8
assert r["reason"] == "time" and abs(r["ret"] - want) < 1e-12 and abs(r["R"] - want / 0.04) < 1e-9, r
# 2. 10 bps slippage
r = L.short(cn, t_ann, idx[30], 4, "atr", 0.001)
ent1, ext1 = 100 * 0.999, 90 * 1.001
assert abs(r["ret"] - (1 - ext1 / ent1 - 0.0005 - 0.0005 * ext1 / ent1 - 0.0001 * 4 / 8)) < 1e-12
# 3. 2x costs double fee and slippage
r = L.short(cn, t_ann, idx[30], 4, "atr", 0.003, k=2.0)
ent2, ext2 = 100 * 0.994, 90 * 1.006
assert abs(r["ret"] - (1 - ext2 / ent2 - 0.001 - 0.001 * ext2 / ent2 - 0.0002 * 4 / 8)) < 1e-12
# 4. stop: bar 31 spikes to 105 -> fill at 104 + slippage
h2 = h.copy(); h2[31] = 105
cn2, _ = coin(o, h2, l, c)
r = L.short(cn2, t_ann, idx[30], 4, "atr", 0.003)
assert r["reason"] == "stop" and abs(r["ret"] - (1 - 104 * 1.003 / ent - 0.0005 - 0.0005 * 104 * 1.003 / ent - 0.0001 / 8)) < 1e-12
# 5. no stop at 1x: the same spike is ignored; a bar reaching 200 liquidates at 200, a gap to 250 fills at 250
r = L.short(cn2, t_ann, idx[30], 4, "liq", 0.003)
assert r["reason"] == "time" and abs(r["ret"] - want) < 1e-12
h3 = h.copy(); h3[32] = 201
cn3, _ = coin(o, h3, l, c)
r = L.short(cn3, t_ann, idx[30], 4, "liq", 0.003)
assert r["reason"] == "liq" and r["exit_px"] == 200.0 and r["ret"] < -1.0 and r["held_h"] == 2.0, r
o4 = o.copy(); o4[32] = 250; h4 = h.copy(); h4[32] = 251
cn4, _ = coin(o4, h4, l, c)
r = L.short(cn4, t_ann, idx[30], 4, "liq", 0.003)
assert r["reason"] == "liq_gap" and r["exit_px"] == 250.0
# 6. funding: +0.1% at bar 32, -0.2% at bar 33; received not scaled by k, paid scaled
f = pd.Series([0.001, -0.002], index=[idx[32], idx[33]])
cn5, _ = coin(o, h, l, c, fund=f)
r = L.short(cn5, t_ann, idx[30], 4, "liq", 0.003)
assert abs(r["fund"] - (0.001 * o[32] / ent - 0.002 * o[33] / ent)) < 1e-12
r = L.short(cn5, t_ann, idx[30], 4, "liq", 0.003, k=2.0)
assert abs(r["fund"] - (0.001 * o[32] / ent2 - 2 * 0.002 * o[33] / ent2)) < 1e-12
# 7. leak: fill at the entry bar's high (100.5) scores higher than the open (100)
r_l = L.short(cn, t_ann, idx[30], 4, "liq", 0.003, leak=True)
assert r_l["o0"] == h[30] and r_l["ret"] > want
# 8. halted perp: bars after 31 removed -> exit at bar 31 close
b = pd.DataFrame(dict(open=o, high=h, low=l, close=c, quote_volume=1.0), index=idx).drop(idx[32:59])
r = L.short(L.Coin("TEST", b, None), t_ann, idx[30], 4, "liq", 0.003)
assert r["reason"] == "halted" and r["exit_px"] == c[31]

# 9. identity with round 10 on real design bars (30 bps, 2ATR stop and no stop on calm coins)
rng = np.random.default_rng(3)
for sym in ("SOLUSDT", "INJUSDT", "ARBUSDT"):
    bars, fu = L.load_bars(sym), L.load_funding(sym)
    assert bars.index.max() < L.BAR_END_DESIGN
    cn = L.Coin(sym, bars, fu)
    for t in bars.index[rng.integers(100, len(bars) - 200, 20)]:
        t = t + pd.Timedelta(minutes=7)
        e = L.entry_hour(t)
        for hold in (24, 168):
            a, z = L.short(cn, t, e, hold, "atr", 0.003), r10.short_trade(cn, t, e, hold, True)
            if a is None or z is None:
                assert a is None and z is None
                continue
            assert abs(a["ret"] - z["ret"]) < 1e-12 and a["reason"] == z["reason"], (sym, t, a, z)
            a, z = L.short(cn, t, e, hold, "liq", 0.003, k=2.0), r10.short_trade(cn, t, e, hold, False, k=2.0)
            if a["reason"] not in ("liq", "liq_gap"):
                assert abs(a["ret"] - z["ret"]) < 1e-12, (sym, t, a, z)
print("test_sim: all checks passed")
