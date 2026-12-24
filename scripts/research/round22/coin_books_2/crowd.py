"""Loader and simple books on the crowd panel."""
from held import *
Q = np.load(ME / "data/crowd.npz", allow_pickle=True); d = pd.DatetimeIndex(Q["days"]); C = [str(c) for c in Q["C"]]; M = Q["M"]; ret, net = Q["ret"].astype(float), Q["net"].astype(float); al = Q["alive"] | (np.abs(ret) > 0); side = Q["side"]
_y = pd.read_parquet(ME / "data/bybit_ls.parquet").shift(-1).reindex(d); V = {k: pd.DataFrame(np.log(np.where(Q[k] > 0, Q[k], np.nan))) for k in Q.files if k[1:2] == "_"} | {"Y_ls": pd.DataFrame(np.log(_y.to_numpy()))}
end = d.searchsorted(pd.Timestamp("2026-12-21")) + 1
rk = lambda x, m=None: pd.DataFrame(np.where(M if m is None else m, x, np.nan)).rank(axis=1, pct=True).to_numpy()
sm = lambda x, n: x.rolling(n, min_periods=1).mean()
def bk(sig, h=3, c=.2, bandq=0., m=None):
    q = rk(sig, m); T, N = q.shape; W = np.zeros((T, N)); L = np.zeros(N, bool); S = L.copy()
    for t in range(T):
        ok = np.isfinite(q[t]) & al[t]
        if ok.sum() < 20: L[:] = S[:] = False; continue
        x = np.where(ok, q[t], .5); L = ok & ((x > 1 - c) | (L & (x > 1 - c - bandq))); S = ok & ((x <= c) | (S & (x <= c + bandq))); W[t] = L / max(L.sum(), 1) / 2 - S / max(S.sum(), 1) / 2
    return sm(pd.DataFrame(W), h).to_numpy()
def go(W, start="2022", band=.001, k=1., stop=end):
    a = d.searchsorted(pd.Timestamp(start)); x, tn = acct(W[a:stop], ret[a:stop], net[a:stop], al[a:stop], side, band, k); return pd.Series(x, d[a:stop]), tn.mean()
