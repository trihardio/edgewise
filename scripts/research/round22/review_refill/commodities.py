"""Commodity Mix (no curve) and China Commodity Ranks: the lab's run() pays for changes of the wished weight, not for the daily trade back to it. The lab's own weights again,
with positions that drift and every trade paid."""
import sys

sys.dont_write_bytecode = True
from common import *

sys.path.insert(0, str(R22 / "picks_commodities"))


def drift(W, r, c, hc, lag=2, wait=None):
    """wait: trade back to the wish only when its own change is due (weights untouched = shares held)"""
    h, R = W.shift(lag).fillna(0).to_numpy(), r.reindex(W.index)[W.columns].fillna(0).to_numpy()
    c, hc = c.reindex(W.index)[W.columns].fillna(0).to_numpy(), hc.reindex(W.index)[W.columns].fillna(0).to_numpy()
    p, out, turn, plain = np.zeros(h.shape[1]), np.zeros(len(h)), 0., 0.
    for t in range(len(h)):
        d = np.abs(h[t] - p)
        out[t] = h[t] @ R[t] - d @ c[t] - np.abs(h[t]) @ hc[t]
        turn += d.sum()
        plain += np.abs(h[t] - h[t - 1]).sum() if t else 0
        p = h[t] * (1 + R[t]) / (1 + out[t])
    return pd.Series(out, W.index), turn / plain


import nocurve as N

w, BK, r, cost = pd.read_pickle(N.D / "west3.pkl")
q = N.avg({g: b.astype(float) for g, b in BK.items() if g not in N.CURVE}, r, cost)
f = read(R22 / "picks_commodities/returns_west_mix_no_curve.csv")
y, k = drift(q, r, *cost)
y.index = pd.DatetimeIndex(y.index)
print("Commodity Mix: trades against wished trades", round(k, 2), "| gap of the plain run to the file", float((N.live(N.run(q, r, cost, 1)).reindex(f.index) - f).abs().max()))
show("Commodity Mix: resized for free (delivered)", f)
save("commodity_mix_no_curve", show("Commodity Mix: ONE ACCOUNT, every resize paid", y.reindex(f.index)))

import china as Z

z = Z.cn_panel()
q = pd.read_pickle(N.D / "cn_chain.pkl")["all", "best third"][0]
T = q.shift(1).where(~z["lock"].reindex(q.index)[q.columns]).ffill().fillna(0)     # the lab's fills: the next close, not on a locked day
c = z["cost"].reindex(q.index)[q.columns].fillna(.002)
y, k = drift(T, z["r"], c, z["roll"].reindex(q.index)[q.columns].astype(float) * 2 * c, lag=1)
f = read(R22 / "picks_commodities/returns_china_picks.csv")
y.index = pd.DatetimeIndex(y.index)
print("China: trades against wished trades", round(k, 2), "| gap of the plain run to the file", float((Z.cn_run(q, z, 1).reindex(f.index) - f).abs().max()))
show("China ranks: resized for free (delivered)", f)
save("china_commodity_ranks", show("China ranks: ONE ACCOUNT, every resize paid", y.reindex(f.index)))
