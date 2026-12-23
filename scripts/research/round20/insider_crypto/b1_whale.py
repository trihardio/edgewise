"""Binance top traders against the crowd, coin by coin, inside each month's top 100 only (so a missing file never tells anything).

lean  = log(top traders' position ratio) - log(all accounts' ratio)     big money longer than the crowd
size  = log(top traders' position ratio) - log(top traders' account ratio)     the bigger of the big are longer
dlean = 7-day change of lean;  dip = lean rises while the coin fell over 7 days (big wallets buying a falling coin)
Day d's 5-minute rows end 23:55, traded at 00:00 of d+1. Long the top fifth, short the bottom fifth, h daily sleeves, 0.15% a side.
"""
import itertools
import json

import numpy as np
import pandas as pd

from ev import D, H, panel
from stats import log, st, yr

R0 = H.parents[3] / "data/cache"
mem = json.loads((R0 / "binance_vision/perp_members_100.json").read_text())
F = {}
for p in (R0 / "round11_positioning/binance_daily").glob("*USDT.parquet"):
    x = pd.read_parquet(p, columns=["day", "ttp_last", "tta_last", "ls_last"]).set_index("day")
    x.index = pd.to_datetime(x.index)
    F[p.stem] = x[~x.index.duplicated()]
A = {k: np.log(pd.DataFrame({s: x[k] for s, x in F.items()}).sort_index()) for k in ("ttp_last", "tta_last", "ls_last")}
days = A["ls_last"].index
mask = pd.DataFrame(False, days, A["ls_last"].columns)
for m, L in mem.items():
    k = (days + pd.Timedelta("1D")).strftime("%Y-%m") == m  # members of the month it is traded in
    mask.loc[k, [s for s in L if s in mask]] = True
import re
nm = {s: re.sub(r"^1(?:000)+", "", s[:-4]) for s in mask}
o, f, q = panel()
P = o[o.index.hour == 0]
P = P.reindex(columns=[nm[s] for s in mask]).set_axis(mask.columns, axis=1)
fd = f.groupby(f.index.normalize()).sum().reindex(P.index).reindex(columns=[nm[s] for s in mask]).set_axis(mask.columns, axis=1).fillna(0)
R = ((P.shift(-1) / P - 1).clip(-.9, 3) - fd).fillna(0)
p7 = P / P.shift(7) - 1
lean = (A["ttp_last"] - A["ls_last"]).where(mask)
size = (A["ttp_last"] - A["tta_last"]).where(mask)
sh = lambda x: x.set_axis(x.index + pd.Timedelta("1D")).reindex(P.index)  # known at the next 00:00
rk = lambda x: x.rank(axis=1, pct=True) - .5
Fx = {"lean": rk(sh(lean)), "size": rk(sh(size)), "dlean": rk(sh((A["ttp_last"] - A["ls_last"]).diff(7).where(mask)))}
Fx["dip"] = rk(Fx["dlean"].where(p7 < -.05))
Fx["riplean"] = rk((-Fx["dlean"]).where(p7 > .05))
print("coin-days", int(lean.notna().sum().sum()), lean.notna().sum(axis=1).groupby(days.year).mean().round().to_dict())
V, V2 = {}, {}
for k, h, side in itertools.product(Fx, (1, 3, 7, 14, 28), (1, -1)):
    x = side * Fx[k]
    n = x.notna().sum(axis=1)
    r = x.rank(axis=1, pct=True)
    w = ((r > .8) * 1.0).div((r > .8).sum(axis=1).clip(lower=1), axis=0) - ((r <= .2) * 1.0).div((r <= .2).sum(axis=1).clip(lower=1), axis=0)
    w = (w.where(n >= 15, 0) / 2).rolling(h, min_periods=1).mean().fillna(0)
    g = (w * R).sum(axis=1)
    c = w.diff().abs().sum(axis=1) * .0015
    V[f"{k}|{h}|{'follow' if side > 0 else 'fade'}"], V2[f"{k}|{h}|{'follow' if side > 0 else 'fade'}"] = g - c, g - 2 * c
V, V2 = (pd.DataFrame(x)[lambda x: (x.index >= "2022-01-01") & (x.index < "2026-10-31")] for x in (V, V2))
T = pd.DataFrame({k: st(V[k]) for k in V}).T
log("binance_whales", [dict(name=k, **T.loc[k]) for k in T.index])
print("versions", len(T), "median Sharpe", T.sh.median())
for k in T.sh.sort_values(ascending=False).index[:6]:
    print(k, T.loc[k].to_dict(), yr(V[k]))
r = []
for a in pd.date_range("2023-01-01", "2026-07-01", freq="6MS"):
    h = V[V.index < a]
    r.append(V2.loc[(V.index >= a) & (V.index < a + pd.DateOffset(months=6)), (h.mean() / h.std()).nlargest(5).index].mean(axis=1) * 0 + V.loc[(V.index >= a) & (V.index < a + pd.DateOffset(months=6)), (h.mean() / h.std()).nlargest(5).index].mean(axis=1))
r = pd.concat(r)
r.to_frame("ret").to_parquet(D / "binance_whales_roll.parquet")
print("rolling best 5", st(r), yr(r))
