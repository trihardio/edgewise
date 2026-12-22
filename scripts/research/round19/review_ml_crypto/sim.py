"""Net daily return of a weight path: trades at the open to the target, drift is traded away, funding of the day charged."""
from panel import *
_R = np.nan_to_num(RET.to_numpy()); _F = FUND.to_numpy()
def run(W, k=1.0, cost=COST, parts=False, R=_R, F=_F):
    W = np.where(np.isfinite(RET.to_numpy()) if R is _R else np.isfinite(R), W, 0)
    R = np.nan_to_num(R)
    px = (W * R).sum(1); fu = -(W * F).sum(1)
    eq = 1 + px + fu; drift = W * (1 + R) / eq[:, None]
    tr = np.abs(W - np.vstack([np.zeros((1, W.shape[1])), drift[:-1]]))
    c = (tr * cost).sum(1) * k
    return (px, fu, -c) if parts else px + fu - c
def stat(r, i=None):
    r = pd.Series(np.asarray(r), i if i is not None else getattr(r, "index", None)); e = (1 + r).cumprod()
    y = (1 + r).groupby(r.index.year).prod() - 1
    return dict(cagr=round(100 * (e.iloc[-1] ** (365.25 / len(r)) - 1), 1), sh=round(r.mean() / r.std() * 365 ** .5, 2),
                dd=round(100 * (1 - e / e.cummax().clip(lower=1)).max(), 1), yrs=" ".join(f"{100*v:+.0f}" for v in y))
