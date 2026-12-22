"""R-B forced selling (and the mirror, forced buying): 1h move of k own-sigma, split by taker flow and funding. Design only.
Forward = coin minus beta x BTC (the hedge), funding of the coin in; first event a coin per hold. Kill: < 0.88% in either half."""
import warnings

import hx
import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
P = hx.load(fields=("open", "close", "quote_volume", "taker", "fund"))
r, beta, resid, sig = hx.base(P)
U = hx.universe(P, 100)
U.loc[U.index < hx.START] = False
qv, tk = P["quote_volume"], P["taker"]
tkm, tks = tk.rolling(720, min_periods=360).mean().shift(1), tk.rolling(720, min_periods=360).std().shift(1)
tz = (tk - tkm) / tks
vs = np.log(qv / qv.rolling(168, min_periods=100).mean().shift(1))
z = resid / sig.shift(1)
f3 = P["fund"].fillna(0).rolling(72).sum()
mkt = r.where(U).mean(axis=1)
mz = mkt / mkt.rolling(720, min_periods=360).std().shift(1)
Y = {h: hx.fwd(P, h) for h in (1, 4, 8, 24, 72)}
del qv, tk, tkm, tks, P


T = r.index
BT = list(r.columns).index("binance:BTCUSDT")
YV = {h: v.to_numpy(np.float32) for h, v in Y.items()}
BV = beta.to_numpy(np.float32)


def score(nm, side, M, h, hedge=True):
    i, j = np.nonzero(M.to_numpy())
    o = np.lexsort((i, j))
    i, j = i[o], j[o]
    keep, last = np.zeros(len(i), bool), {}
    for n, (a, c) in enumerate(zip(i.tolist(), j.tolist())):      # one open position a coin: skip events inside the hold
        if a >= last.get(c, -1):
            keep[n], last[c] = True, a + h
    i, j = i[keep], j[keep]
    y = YV[h][i, j] - (BV[i, j] * YV[h][i, BT] if hedge else 0)
    g = np.isfinite(y)
    t, s = T[i[g]], pd.Series(side * y[g] * 100)
    if len(s) < 40:
        return None
    d = pd.Series(t.floor("D"))
    day = s.groupby(d.to_numpy()).mean()
    od = hx.odd(t)
    tot = s.groupby(d.to_numpy()).sum().sort_values()
    return (nm, h, len(s), len(day), s.mean(), s.median(), (s > 0).mean() * 100, s[od].mean(), s[~od].mean(), day.mean() / day.std() * np.sqrt(len(day)),
            tot.iloc[:-10].sum() / len(s), " ".join(f"{v:+.2f}" for v in s.groupby(np.asarray(t.year)).mean()))


rows = []
for k in (3, 5, 8):
    for side, nm in ((1, "drop"), (-1, "spike")):
        B = U & (z * -side >= k)
        flow = tz * -side >= 1
        crowd = f3 * side > .0009 if side == 1 else f3 < 0
        for tag, M in (("all", B), ("flow", B & flow), ("noflow", B & ~flow), ("flow+vol", B & flow & (vs > 1.5)), ("flow+crowd", B & flow & crowd)):
            for h in Y:
                rows.append(score(f"{nm}{k}_{tag}", side, M, h))
for k in (3, 5):
    M = U.mul(mz <= -k, axis=0).astype(bool)
    for h in Y:
        rows.append(score(f"mktdrop{k}_unhedged", 1, M, h, False))
        rows.append(score(f"mktdrop{k}_worst_fifth", 1, M & (r.where(U).rank(axis=1, pct=True) <= .2), h))
t = pd.DataFrame([x for x in rows if x], columns="event h n days mean med win odd even t_day ex10d by_year".split())
t.to_csv(hx.HERE / "out/events.csv", index=False)
print("cells", len(t))
