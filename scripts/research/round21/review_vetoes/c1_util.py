import re
import numpy as np, pandas as pd
bare = lambda s: re.sub(r"^(1000000|100000|10000|1000|1M)(?=[A-Z])", "", s.removesuffix("USDT"))
def veto(W, X, cap=2.):
    """No long weight where X; the freed money goes pro rata to the other longs, each at most doubled."""
    L = W.clip(0); keep = np.where(X, 0, L); k = keep.sum(1); free = L.sum(1) - k
    g = np.minimum(1 + np.divide(free, k, out=np.zeros_like(k), where=k > 0), cap); return keep * g[:, None] + np.minimum(W, 0)
def st(x):
    e = (1 + x).cumprod(); return dict(cagr=round(float(100 * (e.iloc[-1] ** (365 / len(x)) - 1)), 1), sharpe=round(float(x.mean() / x.std() * 365 ** .5), 2), dd=round(float(100 * (1 - e / np.maximum(e.cummax(), 1)).max()), 1), yr={int(y): round(float(100 * ((1 + g).prod() - 1)), 1) for y, g in x.groupby(x.index.year)})
tt = lambda d: round(float(d.mean() / d.std() * len(d) ** .5), 2)
