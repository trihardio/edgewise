"""R-B2: unhedged flush book against random entries in the same month with the same coins; two gates. Design only."""
import flush as F
import hx
import numpy as np
import pandas as pd

D = F.prep()
rng = np.random.default_rng(17)
P = hx.load(fields=("quote_volume", "taker"))
qv, tk = P["quote_volume"].to_numpy(np.float64), P["taker"].to_numpy(np.float64)
u = D.U[100]
f = np.diff(D.cf, axis=0, prepend=0)
f72 = pd.Series(np.where(u, pd.DataFrame(f).rolling(72).sum(), np.nan).tolist(), D.T).map(np.nanmean) if False else pd.Series(
    np.nansum(np.where(u, pd.DataFrame(f).rolling(72).sum().to_numpy(), 0), 1) / np.maximum(u.sum(1), 1), D.T)
crowd = (f72 > f72.rolling(720, min_periods=360).mean()).to_numpy()
im = pd.Series(np.nansum(np.where(u, (2 * tk - 1) * qv, 0), 1) / np.nansum(np.where(u, qv, 0), 1), D.T)
sell = ((im - im.rolling(720, min_periods=360).mean()) / im.rolling(720, min_periods=360).std() <= -2).to_numpy()
mon = np.asarray(D.T.year * 12 + D.T.month)
by = {m: np.nonzero(mon == m)[0] for m in np.unique(mon)}


def control(x, n=300, H=24):
    """Same coins, same number of baskets, a random hour of the same month."""
    ti = D.T.get_indexer(x.index) - 1
    js = [F.pick(D, t, 100) for t in ti]
    out = np.empty(n)
    for k in range(n):
        s = [F.basket(D, min(int(rng.choice(by[mon[t]])), len(D.T) - H - 2), j, H, False)[0] for t, j in zip(ti, js)]
        out[k] = np.nanmean(s) * 100
    return out


rows = {}
for K in (3.0, 4.0, 5.0):
    ev = F.signal(D, 100, K)[1]
    for g, m in (("", ev), ("crowded", ev[crowd[ev]]), ("not crowded", ev[~crowd[ev]]), ("selling", ev[sell[ev]])):
        x = F.run(D, hedge=False, ev=m)
        if len(x) < 25:
            continue
        s = F.stats(x, 3, 3.5)
        c = control(x)
        rows[f"K{K:.0f} {g}"] = s | dict(rnd=c.mean(), rnd95=np.percentile(c, 95), pct=(c < x.g.mean()).mean() * 100)
t = pd.DataFrame(rows).T
t.to_csv(hx.HERE / "out/flush_v2.csv")
