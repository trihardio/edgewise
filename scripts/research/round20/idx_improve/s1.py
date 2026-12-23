"""A voter on a losing streak loses its vote. Every voter's own paper account keeps running, so it can earn the vote back; the real money sits in bills meanwhile."""
from hedge import *
S = "15 streak"; f = lambda t, W, **k: fin(W, tag=t, S=S, minw=.015, **k); eqs = {}
def sv(b, M, rule, size=True):
    W = np.zeros((T, N), "float32"); V = voters(b, M)
    for n in sorted({x for y, q in V.items() if y <= YR[-1] for x in q}):
        s = ver(b, n); sl = [w(s, 1., mult=sized(s) if size else s["mult"])]; a = at("2009-12-01")
        if (b, n, size) not in eqs: e = np.ones(T); e[a:] = (1 + run(sl, start="2009-12-01")).cumprod().to_numpy(); eqs[b, n, size] = e
        z = np.array([(1. / len(V[y]) if n in V.get(y, []) else 0.) for y in YR]); run(sl, start="2009-12-01", wout=W, wscale=z * rule(eqs[b, n, size]))
    return W
ma = lambda n, lo=0.: (lambda e: np.where(e >= pd.Series(e).rolling(n, min_periods=1).mean().to_numpy(), 1., lo))
fall = lambda x, lo=0., win=250: (lambda e: np.where(e >= (1 - x) * pd.Series(e).rolling(win, min_periods=1).max().to_numpy(), 1., lo))
ret = lambda n, lo=0.: (lambda e: np.where(e >= pd.Series(e).shift(n).bfill().to_numpy(), 1., lo))
R = {"always": lambda e: np.ones(T)}
for n in (20, 50, 100): R[f"above own {n}d mean"] = ma(n); 
R["above own 50d mean, else half"] = ma(50, .5)
for x in (.05, .08, .12, .16): R[f"within {x:.0%} of own year peak"] = fall(x)
R["within 8%, else half"] = fall(.08, .5); R["within 12%, else half"] = fall(.12, .5)
for n in (21, 63): R[f"up over {n}d"] = ret(n)
R["REVERSED: only if 8% under peak"] = lambda e: 1 - fall(.08)(e)
for k, r in R.items(): f(k, .5 * sv("L", 40, r) + .5 * sv("N", 30, r))
f("within 8%, flat size", .5 * sv("L", 40, R["within 8% of own year peak"], False) + .5 * sv("N", 30, R["within 8% of own year peak"], False))
