"""Stops and targets on the flush trades, 15m path, stop checked before target in a bar, stop fills at the worse of stop and bar open, then slippage. Design."""
import hx
import numpy as np
import pandas as pd

Z = np.load(hx.HERE / "cache/exec_d.npz")
m = (Z["sig"] == "flush") & np.isfinite(Z["A"][:, 0, 0]) & np.isfinite(Z["atr"])
A, slip, atr = Z["A"][m], Z["slip"][m], Z["atr"][m]
when = pd.DatetimeIndex(Z["when"][m]).tz_localize("UTC")
o = A[:, 0, 0]
R = A / o[:, None, None] - 1
n = len(A)
last = np.where(np.isfinite(R[:, 96, 0]), R[:, 96, 0], R[:, 95, 3])
print("MAE quantiles %", np.round(np.nanquantile(np.nanmin(R[:, :96, 2], 1), [.05, .1, .25, .5]) * 100, 1), "MFE", np.round(np.nanquantile(np.nanmax(R[:, :96, 1], 1), [.5, .75, .9]) * 100, 1))
rows = []
a = atr / o
for nm, st, tp in [("time only", None, None)] + [(f"stop {k} ATR", k * a, None) for k in (2, 3, 5, 8)] + [(f"stop {k}%", np.full(n, k / 100), None) for k in (10, 15, 25)] + [
        (f"stop 15% tp {k}%", np.full(n, .15), np.full(n, k / 100)) for k in (5, 10)] + [("stop 5 ATR tp 5 ATR", 5 * a, 5 * a)]:
    r, hit = last.copy(), np.zeros(n)
    si = np.full(n, 999) if st is None else np.where((R[:, :96, 2] <= -st[:, None]).any(1), (R[:, :96, 2] <= -st[:, None]).argmax(1), 999)
    ti = np.full(n, 999) if tp is None else np.where((R[:, :96, 1] > tp[:, None]).any(1), (R[:, :96, 1] > tp[:, None]).argmax(1), 999)
    s, g = (si <= ti) & (si < 999), ti < si
    if st is not None:
        r[s] = np.minimum(-st[s], R[np.nonzero(s)[0], si[s], 0])
    if tp is not None:
        r[g] = tp[g]
    net = (r - 2 * (5e-4 + slip)) * 100
    b = pd.Series(net).groupby(when).mean()
    od = hx.odd(b.index)
    w, l = net[net > 0].mean(), -net[net <= 0].mean()
    d = b.groupby(b.index.floor("D")).sum().sort_values()
    rows.append((nm, s.mean() * 100, net.mean(), (net > 0).mean() * 100, l / (w + l) * 100, b.mean(), b[od].mean(), b[~od].mean(), b.min(), d.iloc[:-10].sum() / len(b)))
print(pd.DataFrame(rows, columns="exit stopped% net_trade win breakeven_win net_basket odd even worst_basket ex10".split()).round(2).to_csv(index=False, sep=";"))
