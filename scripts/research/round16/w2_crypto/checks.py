"""Proofs: (1) causality of F1 and F4 signals: bars after the decision are replaced by garbage and the decision must
not change; (2) F1's walker against the round 15 W1 walker on V09 (fixed exits) BTC trades of 2021."""
from __future__ import annotations

import numpy as np
import pandas as pd

import f1lib
import f4
from f1lib import Coin, Ver, run_coin

cn = Coin("BTCUSDT")
v = Ver("V01")
ref = pd.DataFrame(run_coin(cn, v, days=np.arange(400, 430)))
r0 = ref.iloc[5]
g_dec = int(r0.day) * 1440 + int(r0.j)          # last closed bar of the decision
s0 = f1lib.session(cn, 0, 1440, 14)
before = (s0.ub[int(r0.day), int(r0.j)], s0.vwap[int(r0.day), int(r0.j)], s0.c[int(r0.day), int(r0.j)])
for a in ("o", "h", "l", "c", "qv", "tpv"):
    arr = getattr(cn, a).copy()
    setattr(cn, a, arr)
    arr[g_dec + 1:] = arr[g_dec + 1:] * 7.0 + 1.0   # garbage after the decision bar
s1 = f1lib.session(cn, 0, 1440, 14)
after = (s1.ub[int(r0.day), int(r0.j)], s1.vwap[int(r0.day), int(r0.j)], s1.c[int(r0.day), int(r0.j)])
print("F1 causality: UB, VWAP, close at the decision before/after garbage:", np.round(before, 4), np.round(after, 4))
assert np.allclose(before, after)

cn = Coin("BTCUSDT")
w = np.array([0.062, 0.196, 0.407, 0.261, -0.087, -0.053, -0.344])
s = f4.signals(cn, w)
row = s[(s.up | s.dn) & s.q.notna()].iloc[1000]
g = int(row.g)
for a in ("o", "h", "l", "c"):
    arr = getattr(cn, a).copy()
    setattr(cn, a, arr)
    arr[g + 1:] = arr[g + 1:] * 7.0 + 1.0
s2 = f4.signals(cn, w).set_index("g").loc[g]
print("F4 causality: q, m, up/dn before", round(row.q, 6), round(row.m, 6), row.up, row.dn,
      "after", round(s2.q, 6), round(s2.m, 6), s2.up, s2.dn)
assert np.isclose(row.q, s2.q) and np.isclose(row.m, s2.m) and row.up == s2.up

# (2) walker reconciliation on V09
cn = Coin("BTCUSDT")
v9 = Ver("V09", trail="none", target_r=2.0)
d0 = int((pd.Timestamp("2021-01-01", tz="UTC") - cn.t0) / pd.Timedelta(days=1))
t9 = pd.DataFrame(run_coin(cn, v9, days=np.arange(d0, d0 + 365)))
b = f4.Adapter(cn)
diffs = []
for r in t9.itertuples():
    D = b.m0 + r.day * 1440 + r.j + 1                 # decision minute
    end_g = r.day * 1440 + 1440
    anc = r.entry / (1 + r.side * r.S)                  # the anchor open (my stop)
    s_w1 = (1 - anc / r.entry) if r.side == 1 else (anc / r.entry - 1)   # W1 puts its stop at e x (1 - side x S)
    t_w1 = 2.0 * r.S / s_w1                             # same target price
    w = f4.w1.walk(b, D, int(r.side), "mkt", 0.0, 0, float(s_w1), float(t_w1), int(end_g - r.g_fill), False, 1.0)
    diffs.append(abs(w["net"] - r.net) / r.S if w else np.nan)   # in my R units
diffs = np.array(diffs)
print("V09 BTC 2021:", len(t9), "trades; W1 walker |R diff| median", float(np.nanmedian(diffs)), "max",
      float(np.nanmax(diffs)), "share > 0.01R", float(np.mean(diffs > 0.01)))
