"""Targets of many bags -> one real account. Library for final steps."""
from hm import *
from pick import LAMS
LIB.sim.argtypes = [L, L, VP, VP, VP, VP, ctypes.c_double, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_double, ctypes.c_int, L, L, VP, VP]
def target(c, bags, lam, half=0, lead=720):
    """Average of the bags, smoothed (half-life in hours), scaled so that the last 30 days' average gross is 1."""
    M = sum(np.load(D / b / f"{c.Y}.npy", mmap_mode="r")[LAMS.index(lam)].astype(np.float32) for b in bags); return shape(c, M, half, lead)
def shape(c, M, half=0, lead=720):
    if half: M = pd.DataFrame(M).ewm(halflife=half, adjust=False).mean().to_numpy(np.float32).copy(); M *= pd.DataFrame(c.u.T.astype(np.float32)).rolling(24, min_periods=1).max().to_numpy(np.float32)
    g = pd.Series(np.abs(M).sum(1)).replace(0, np.nan).rolling(lead, min_periods=24).mean().to_numpy(np.float32); return np.ascontiguousarray(np.nan_to_num(M / g[:, None]), np.float32)
def sim(c, W, band=.002, edge=1, every=1, phase=0, k=1., lag=0, side=None, end=None):
    o, tu = np.zeros(c.T, np.float32), np.zeros(c.T, np.float32); e = end or c.end; LIB.sim(c.T, c.N, ptr(W), ptr(c.ret), ptr(c.net), ptr(c.side if side is None else side), band, edge, every, phase, k, lag, c.w0, e, ptr(o), ptr(tu))
    x = pd.Series(o[c.w0:e], c.idx[c.w0:e]); return (1 + x).resample("D").prod() - 1, float(tu[c.w0:e].sum() / (e - c.w0) * 24)
