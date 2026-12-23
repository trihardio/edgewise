"""One simulator for all event rules, on 4-hour bars.

Each event opens w of the account in the coin at the first 4-hour open 10+ minutes after it was public, holds `hold` bars, then closes.
A coin already open on the same side is not stacked. Total coin gross is scaled to at most `cap`.
Hedge, the other side of the same size: "btceth" half BTC half ETH, "alts" the 30 most traded other coins (set monthly), "twins" the 10 liquid
coins whose last 7 days looked most like this coin's. risk: size each coin for the same expected daily swing, at most twice w.
Costs on every change of weight: 0.07% majors, 0.15% other coins; real funding on every leg.
"""
import numpy as np
import pandas as pd

MAJ = ("BTC", "ETH", "SOL")


class Sim:
    def __init__(self, o, f, qv, minvol=0.0):
        self.o, self.idx, self.cols = o, o.index, o.columns
        r = (o.shift(-1) / o - 1).clip(-.9, 5)
        self.alive = r.notna().to_numpy()
        self.R = np.nan_to_num((r - f.reindex(o.index).fillna(0)).to_numpy())
        self.vol = (qv.rolling(180, min_periods=30).mean().shift(1) * 6).to_numpy(copy=True)
        self.minvol = minvol
        self.cost = np.where(np.isin(o.columns, MAJ), .0007, .0015)
        self.h = [o.columns.get_loc("BTC"), o.columns.get_loc("ETH")]
        self.sd = r.rolling(180, min_periods=42).std().shift(1).to_numpy() * 6 ** .5  # daily volatility, known before the bar
        self.past = (o / o.shift(42) - 1).to_numpy()
        month = pd.Series(self.idx.year * 12 + self.idx.month)
        self.B = np.zeros(self.R.shape, "float32")
        for a in np.flatnonzero(month.diff().fillna(1).to_numpy()):
            v = np.where(self.alive[a] & ~np.isin(o.columns, MAJ) & np.isfinite(self.vol[a]), self.vol[a], -1)
            k = np.argsort(-v)[:30]
            self.B[a:, :] = 0
            self.B[a:, k[v[k] > 0]] = 1 / max((v[k] > 0).sum(), 1)

    def twins(self, a, c, n=10):
        p = np.where(self.alive[a] & (self.vol[a] >= 2e6), np.abs(self.past[a] - self.past[a, c]), np.inf)
        p = np.where(np.isfinite(p), p, np.inf)
        p[c] = np.inf
        k = np.argsort(p)[:n]
        return k[np.isfinite(p[k])]

    def run(self, ev, hold, w=.1, hedge="btceth", cost=1.0, delay=0, stop=None, detail=False, risk=None, cap=1.0, weights=False):
        hedge = "btceth" if hedge is True else hedge
        i = self.idx.searchsorted(ev.t.to_numpy() + np.timedelta64(10, "m")) + delay
        j = self.cols.get_indexer(ev.coin)
        W = np.zeros_like(self.R)
        T2 = np.zeros_like(self.R) if hedge == "twins" else None
        n = len(self.idx)
        rows = []
        for a, c, s in sorted(zip(i, j, ev.side.to_numpy())):
            if c < 0 or a >= n - 1 or not self.alive[a, c] or not self.vol[a, c] >= self.minvol or np.sign(W[a, c]) == s:
                continue
            e = min(a + hold, n)
            if stop is not None:  # checked at 4-hour opens, out at the next one
                p = np.cumprod(1 + s * self.R[a:e, c]) - 1
                k = np.flatnonzero(p < -stop)
                e = min(e, a + k[0] + 1) if len(k) else e
            z = w * min(2.0, risk / self.sd[a, c]) if risk and self.sd[a, c] > 0 else w
            W[a:e, c] = s * z
            if hedge == "twins":
                k = self.twins(a, c)
                k = k if len(k) else self.h  # a new coin has no 7-day past: BTC and ETH instead
                T2[a:e, k] -= s * z / len(k)
            rows.append((self.idx[a], self.cols[c], s, a, c, e, z))
        W *= self.alive
        g = np.maximum(np.abs(W).sum(1, keepdims=True) / cap, 1)
        W /= g
        gross = np.abs(W).sum(1)
        if hedge == "twins":
            W += T2 * self.alive / g
        elif hedge == "alts":
            W -= W.sum(1, keepdims=True) * self.B * self.alive
        elif hedge:
            net = W.sum(1)
            for h in self.h:
                W[:, h] -= net / 2
        if weights:
            return W
        d = np.abs(np.diff(W, axis=0, prepend=0))
        p = pd.Series((W * self.R).sum(1) - (d * self.cost).sum(1) * cost, self.idx)
        day = (1 + p).groupby(p.index.normalize()).prod() - 1
        if not detail:
            return day
        T = pd.DataFrame(rows, columns=["t", "coin", "side", "a", "c", "e", "z"])
        M = (self.R[:, self.h[0]] + self.R[:, self.h[1]]) / 2
        out = []
        for s, a, c, e in T[["side", "a", "c", "e"]].itertuples(index=False):
            x = np.prod(1 + self.R[a:e, c]) - 1
            h = 0.0
            if hedge == "twins":
                k = self.twins(a, c)
                k = k if len(k) else self.h
                h = (np.prod(1 + self.R[a:e][:, k], axis=0) - 1).mean() + s * .003
            elif hedge == "alts":
                h = np.prod(1 + self.R[a:e] @ self.B[a]) - 1 + s * .003
            elif hedge:
                h = np.prod(1 + M[a:e]) - 1 + s * .0014
            out.append(s * (x - h) - 2 * self.cost[c])
        T["r"] = out
        T["gross"] = gross[T.a]
        return day, T


if __name__ == "__main__":  # self-check on a made-up panel
    ix = pd.date_range("2024-01-01", periods=60, freq="4h")
    o = pd.DataFrame(100.0, ix, ["BTC", "ETH", "AAA"])
    o.loc[ix[11]:, "AAA"] = 90.0
    S = Sim(o, o * 0, o * 1e6)
    S.vol[:] = 1e9
    ev = pd.DataFrame(dict(t=[ix[10] - pd.Timedelta("1h")], coin=["AAA"], side=[-1]))
    d, T = S.run(ev, 6, w=.5, hedge=False, detail=True)
    assert abs((1 + d).prod() - (1 - .00075) * (1 + .05) * (1 - .00075)) < 1e-4, (1 + d).prod()  # sold at 100 before the fall, bought at 90
    assert T.a[0] == 10 and abs(T.r[0] - .097) < 1e-9
    d = S.run(ev.assign(t=ix[10] - pd.Timedelta("5min")), 6, w=.5, hedge=False)
    assert (1 + d).prod() < 1  # public 5 minutes before the open: too late for it, the fall is missed
    W = S.run(ev, 6, w=.5, weights=True)
    assert np.allclose(W[10], [.25, .25, -.5]) and np.allclose(W.sum(1), 0)
    print("ok")
