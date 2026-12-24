import numpy as np, pandas as pd
def mask(F, days, names, L, lag=0):
    """row t true = flagged on the evening of session t. L: [(kind, sessions; 0 = until the last day)]"""
    days = pd.DatetimeIndex(days); pos = {str(c)[-4:]: i for i, c in enumerate(names)}; m = np.zeros((len(days), len(names)), bool)
    for k, n in L:
        q = F[(F.kind == k) & F.code.isin(pos)]; a = days.searchsorted(q.d0) + lag; b = a + n if n else days.searchsorted(pd.to_datetime(q.d1), "right") + lag
        for s, e, c in zip(a, b, q.code): m[s:e, pos[c]] = True
    return m
