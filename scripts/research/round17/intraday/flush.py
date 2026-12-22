"""R-B1 flush book: the average top-N coin falls >= K sigma in one hour -> next open buy the coins that fell most, short beta x BTC, exit after H hours.
Basket notional 1/T of equity, at most T baskets open. Memecoins are out (2.1% round trip). Costs a side: 0.15% alts, 0.07% BTC/ETH."""
import warnings
from types import SimpleNamespace as NS

import hx
import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")


def prep(tag="d", start=hx.START):
    P = hx.load(tag, ("open", "close", "quote_volume", "fund"))
    r, beta, resid, sig = hx.base(P)
    import sys
    sys.path.insert(0, str(hx.HERE.parents[1] / "round16/p2_crypto"))
    import lib
    cls = np.array([lib.coin_class(k.split(":")[1]) for k in r.columns])
    U = {n: hx.universe(P, n) for n in (40, 100)}
    o, c = P["open"], P["close"]
    px = o.fillna(c.ffill(limit=72))                                  # dead coin: last close
    return NS(T=r.index, cols=list(r.columns), r=r.to_numpy(np.float32), beta=beta.fillna(1).to_numpy(np.float32), px=px.to_numpy(np.float64),
              cf=P["fund"].fillna(0).cumsum().to_numpy(np.float64), U={k: v.to_numpy() for k, v in U.items()}, cls=cls,
              side=np.where(cls == "major", 7e-4, 15e-4), start=start, B=list(r.columns).index("binance:BTCUSDT"))


def signal(D, top=100, K=3.0):
    u = D.U[top]
    with np.errstate(all="ignore"):
        m = pd.Series(np.nanmean(np.where(u, D.r, np.nan), axis=1), D.T)
    m[u.sum(1) < 25] = np.nan
    z = m / m.rolling(720, min_periods=360).std().shift(1)
    return z, np.nonzero((z <= -K).to_numpy() & (D.T >= D.start))[0]


def pick(D, t, top, q=.2, n=None, worst=True):
    j = np.nonzero(D.U[top][t] & np.isfinite(D.r[t]) & np.isfinite(D.px[t + 1]) & (D.cls != "meme"))[0]
    j = j[j != D.B]
    j = j[np.argsort(D.r[t][j] if worst else -D.r[t][j], kind="stable")]
    return j[:n or max(3, int(round(len(j) * q)))]


def basket(D, t, j, H, hedge=True):
    """Net-of-funding return of the basket per 1 of long notional, and its cost."""
    a, b = t + 1, t + 1 + H
    y = D.px[b, j] / D.px[a, j] - 1 - (D.cf[b - 1, j] - D.cf[a - 1, j])
    bt = D.px[b, D.B] / D.px[a, D.B] - 1 - (D.cf[b - 1, D.B] - D.cf[a - 1, D.B])
    w = D.beta[t, j].mean() if hedge else 0
    return np.nanmean(y) - w * bt, 2 * D.side[j].mean() + 2 * w * D.side[D.B]


def run(D, K=3.0, top=100, q=.2, n=None, H=24, hedge=True, T=3, worst=True, ev=None):
    ev = signal(D, top, K)[1] if ev is None else ev
    open_, rows = [], []
    for t in ev:
        if t + 1 + H >= len(D.T):
            continue
        open_ = [x for x in open_ if x > t]
        if len(open_) >= T:
            continue
        j = pick(D, t, top, q, n, worst)
        g, c = basket(D, t, j, H, hedge)
        open_.append(t + H)
        rows.append((D.T[t] + pd.Timedelta(hours=1), g * 100, c * 100, len(j)))
    return pd.DataFrame(rows, columns=["t", "g", "c", "n"]).set_index("t")


def stats(x, T, yrs):
    net, net2 = x.g - x.c, x.g - 2 * x.c
    o = hx.odd(x.index)
    d = (net / T).groupby(x.index.floor("D")).sum()
    full = d.reindex(pd.date_range(x.index[0].floor("D"), x.index[0].floor("D") + pd.Timedelta(days=int(yrs * 365)), freq="D"), fill_value=0)
    eq = (1 + full / 100).cumprod()
    return dict(n_yr=len(x) / yrs, gross=x.g.mean(), cost=x.c.mean(), net=net.mean(), net2x=net2.mean(), win=(net > 0).mean() * 100, odd=net[o].mean(), even=net[~o].mean(),
                o2=net2[o].mean(), e2=net2[~o].mean(), t=d.mean() / d.std() * np.sqrt(len(d)), ex10=d.sort_values().iloc[:-10].sum() * T / len(x), pct_yr=d.sum() / yrs,
                sr=full.mean() / full.std() * np.sqrt(365), dd=-(eq / eq.cummax() - 1).min() * 100, yr=" ".join(f"{v:+.2f}" for v in net.groupby(x.index.year).mean()))


if __name__ == "__main__":
    D = prep()
    V = {"centre": {}, "K2.5": dict(K=2.5), "K4": dict(K=4.0), "K5": dict(K=5.0), "top40": dict(top=40), "worst10": dict(n=10), "worst5": dict(n=5), "half": dict(q=.5),
         "H4": dict(H=4), "H8": dict(H=8), "H48": dict(H=48), "H72": dict(H=72), "unhedged": dict(hedge=False), "T1": dict(T=1), "CONTROL best fifth": dict(worst=False)}
    rows = {k: stats(run(D, **v), v.get("T", 3), 3.5) for k, v in V.items()}
    t = pd.DataFrame(rows).T
    t.to_csv(hx.HERE / "out/flush_v1.csv")
