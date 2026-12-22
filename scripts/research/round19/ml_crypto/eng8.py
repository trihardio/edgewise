"""8-hour steps in the shape of the daily panel, so the daily engine, trees and book-of-books run on it unchanged.

Row label t+1 carries the return from fill t to fill t+1; weights decided at t earn it (pnl() lags by one row)."""
from opt import *
from rff import Rff  # noqa: F401


class P8:
    def __init__(self, fill="1"):
        P = Panel(); self.D = P
        z = np.load(ME / "data/p8.npz")
        o, f = z["o" + fill], z["f" + fill]
        self.idx = pd.date_range("2020-01-01", periods=len(o), freq="8h", tz="UTC"); self.cols = P.cols
        r = np.full_like(o, np.nan); r[1:] = o[1:] / o[:-1] - 1
        r = np.clip(r, -.95, 3)
        n = np.nan_to_num(r); n[1:] -= np.where(np.isfinite(r[1:]), f[:-1], 0)
        self.ret, self.net = pd.DataFrame(r, self.idx, P.cols), pd.DataFrame(n, self.idx, P.cols)
        self.side = P.side
        day = P.idx.get_indexer(self.idx.floor("D") - pd.Timedelta(days=1)); self.day = day
        g = lambda x: pd.DataFrame(np.where(day[:, None] >= 0, x.to_numpy(np.float32)[day], np.nan), self.idx, P.cols)  # noqa: E731
        self.rank, self.vol = g(P.rank), g(P.vol)

    def uni(self, top, *_):                 # rows only exist for coins already inside the flow book's universe
        return self.rank <= top


def load8(p, daily=True, hs=(1, 3, 9, 21, 42)):
    """One row per coin-step: hourly facts, daily facts of the last closed day, forward returns from the fill."""
    X = pd.read_parquet(ME / "data/x8.parquet").rename(columns={"d": "day"}).rename(columns={"t": "d"})
    t, s = X.d.to_numpy().astype(int), X.s.to_numpy().astype(int)
    X["rank"], X["vol"] = p.rank.to_numpy()[t, s], p.vol.to_numpy()[t, s]
    c = np.vstack([np.zeros((1, len(p.cols))), np.cumsum(p.net.to_numpy(np.float64), 0)])      # c[k] = sum of rows < k
    for h in hs:
        e = np.minimum(t + 1 + h, len(c) - 1)
        X[f"y{h}"] = np.where(t + 1 + h <= len(c) - 1, c[e, s] - c[t + 1, s], np.nan).astype(np.float32)
    cols = [k for k in X if k not in ("d", "s", "day", "rank", "vol", "v168raw") and not k.startswith("y")]
    if daily:
        L = pd.read_parquet(ME.parent / "flowbook/data/long.parquet"); dc = [k for k in L if k not in META]
        at = np.full((len(p.D.idx), len(p.cols)), -1, np.int32); at[L.d.to_numpy().astype(int), L.s.to_numpy().astype(int)] = np.arange(len(L))
        i = at[X.day.to_numpy().astype(int), s]; assert (i >= 0).mean() > .99, (i >= 0).mean()
        E = pd.DataFrame(np.where(i[:, None] >= 0, L[dc].to_numpy(np.float32)[i], np.nan), columns=["d_" + k for k in dc])
        X = pd.concat([X, E], axis=1); cols += list(E)
    return X, cols


def day(x):
    """8-hour returns to UTC days."""
    x = x.copy(); x.index = x.index - pd.Timedelta(hours=8)
    return (1 + x).resample("D").prod() - 1
