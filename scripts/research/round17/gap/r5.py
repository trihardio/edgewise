"""R5 Binance perp against Bybit perp, hourly closes, next open. Short the dear one, long the cheap one. Design only."""
import numpy as np
import pandas as pd
from common import H, Panel, roll_med_daily

P = Panel("design", "po pc pq fr sc")
n = len(P.syms)
B = {k: np.full(P.po.shape, np.nan, np.float32) for k in ("open", "close", "turnover")}
bf = np.zeros(P.po.shape, np.float32)
D = H / "cache/bybit_design"
have = 0
for j, s in enumerate(P.syms):
    f = D / f"{s}.parquet"
    if not f.exists():
        continue
    d = pd.read_parquet(f)
    d.index = pd.DatetimeIndex(d.index).as_unit("ns")
    d = d[~d.index.duplicated()].reindex(P.idx)
    d[~(d.turnover > 0)] = np.nan
    for k in B:
        B[k][:, j] = d[k].to_numpy()
    r = pd.read_parquet(D / f"{s}_f.parquet").rate
    if len(r):
        r.index = pd.DatetimeIndex(r.index).as_unit("ns").round("h")
        bf[:, j] = r.groupby(level=0).sum().reindex(P.idx).fillna(0).to_numpy()
    have += 1
g, go = P.pc / B["close"] - 1, P.po / B["open"] - 1
med = np.nanmedian(np.where(np.abs(g) < .5, g, np.nan), 0)
bad = np.abs(med) > .005
print("coins", have, "ratio not 1:", list(P.syms[bad]))
liq = (np.nan_to_num(roll_med_daily(P.pq)) >= 5e6) & (np.nan_to_num(roll_med_daily(np.nan_to_num(B["turnover"]))) >= 5e6) & ~bad & np.isfinite(g)
print("liquid coin-years", round(liq.sum() / 8766, 1), "| hours a coin-year past level", {x: round((liq & (np.abs(g) > x)).sum() / liq.sum() * 8766, 1) for x in (.003, .005, .01, .02)})
cA, cB = np.nancumsum(np.nan_to_num(P.fr), 0), np.nancumsum(bf, 0)
cost = 2 * (.0005 + .00055 + 2 * P.slip)
rows = []
for x in (.005, .0075, .01, .015, .02, .03):
    ev = []
    for j in range(n):
        last = -99
        for t in np.flatnonzero(liq[:, j] & (np.abs(g[:, j]) > x) & (np.abs(g[:, j]) < .5)):
            if t - last >= 24 and t < len(g) - 80:
                ev.append((t, j))
            last = t
    if not ev:
        continue
    t, j = np.array(ev).T
    s = np.sign(g[t, j])                                                             # +1: Binance dear, short Binance, long Bybit
    r = dict(x=x * 100, n=len(t), days=len(set(t // 24)), binance_dear=(s > 0).mean() * 100, close=np.nanmean(np.abs(g[t, j])) * 100, open=np.nanmean(s * go[t + 1, j]) * 100, open_med=np.nanmedian(s * go[t + 1, j]) * 100)
    for h in (1, 4, 24, 72):
        u, e = t + 1, t + 1 + h
        gain = s * ((B["open"][e, j] / B["open"][u, j] - P.po[e, j] / P.po[u, j]) + (cA[e, j] - cA[u, j]) - (cB[e, j] - cB[u, j]))
        net = (gain - cost[j]) * 100
        q = np.asarray(P.idx[u].quarter % 2 == 1)
        r[f"net{h}h_odd"], r[f"net{h}h_even"] = np.nanmean(net[q]), np.nanmean(net[~q])
        if h == 24:
            v = np.isfinite(net)
            r["win24"] = (net[v] > 0).mean() * 100
            r["by_year"] = " ".join(f"{y}:{np.nanmean(net[P.idx[u].year == y]):+.2f}/{(P.idx[u].year == y).sum()}" for y in (2021, 2022, 2023))
    rows.append(r)
t = pd.DataFrame(rows).round(2)
t.to_csv(H / "r5.csv", index=False)
print(t.to_string(index=False))
