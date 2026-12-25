"""Any book at any hour of the day: prices and funding from px24 (round 16's 1h files). at(B, H) -> the same book, row t filled at H:00 UTC of day t and held to H:00 of the next day."""
from bands import *
_M = np.load(ME / "data/px24_meta.npz"); DD = pd.DatetimeIndex(_M["d"]); PC = [str(c) for c in _M["cols"]]; PX = np.load(ME / "data/px24.npy", mmap_mode="r"); FU = np.load(ME / "data/fu24.npy", mmap_mode="r")

def at(B, H, end="2026-11-29"):
    j = [PC.index(c) for c in B["cols"]]; a, z = max(B["d"][0], DD[0]), min(pd.Timestamp(end), B["d"][-1]); ib, iz = B["d"].get_loc(a), B["d"].get_loc(z) + 1; k = DD.get_loc(a); n = iz - ib
    X = np.asarray(PX[k:k + n + 1])[:, :, j].astype(float); L = pd.DataFrame(X.reshape(-1, len(j))).ffill().to_numpy().reshape(X.shape); p0, al = L[:n, H], np.isfinite(X[:n, H]); p1 = L[1:, H]; ret = np.where(al, p1 / np.where(p0 > 0, p0, 1) - 1, 0); ret = np.nan_to_num(ret)
    f = np.asarray(FU[k:k + n + 1])[:, :, j].astype(float); fu = f[:n, H + 1:].sum(1) + f[1:, :H + 1].sum(1)              # stamps after the fill, up to and with the next fill's hour
    W = np.where(al, B["W"][ib:iz], 0); return B | dict(W=W, ret=ret, net=ret - fu, al=al, d=B["d"][ib:iz], start=str(max(pd.Timestamp(B["start"]), a).date()))
