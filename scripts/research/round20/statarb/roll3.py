"""The same rolling choice under harder assumptions: twice the costs, orders that must be traded 0.5%, 1% or 2% through."""
from lad import *
import itertools
def grid(**kw):
    base = {(m, H, top, tp, nm): net2(m, H, 1, nm, top=top, tp=tp, **kw)[0] for m, H, top, tp, nm in itertools.product((5, 7, 10, 14, 20), (4, 16, 48, 95), (20, 40, 100), (None, .8), (1, 6))}
    sets = [(5,), (7,), (10,), (14,), (5, 10), (7, 14), (5, 7, 10, 14), (7, 10, 14, 20)]
    return np.stack([sum(base[(m, H, top, tp, nm)] for m in ms)/len(ms) for ms in sets for H, top, tp, nm in itertools.product((4, 16, 48, 95), (20, 40, 100), (None, .8), (1, 6))], 1)
for lab, kw in (("2x costs", dict(k=2)), ("0.5% through", dict(thru=.005)), ("1% through", dict(thru=.01)), ("2% through", dict(thru=.02))):
    X = grid(**kw); d = np.zeros(ND)
    for y in range(2021, 2027): tr = (DYR < y) & (np.arange(ND) >= 60); S = X[tr].mean(0)/np.maximum(X[tr].std(0), 1e-9); d[DYR == y] = X[DYR == y, int(np.argmax(S))]
    c, s, dd = st(d[DYR >= 2021]); print(f"{lab:14s} rolling {c:.1f}% a year, Sharpe {s:.2f}, drawdown {dd:.1f}% | {yrs(d, 2021)} | all 384 versions 2021-26: median {np.median((np.prod(1+X[DYR >= 2021], 0)**(365/(DYR >= 2021).sum())-1)*100):.1f}%, share positive {(np.prod(1+X[DYR >= 2021], 0) > 1).mean()*100:.0f}%; 2025-26 share positive {(np.prod(1+X[DYR >= 2025], 0) > 1).mean()*100:.0f}%", flush=True)
