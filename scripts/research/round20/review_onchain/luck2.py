"""Coin names shuffled, for the best 5, 20, 45 and all 90 versions at once (my rebuild). python luck2.py <seed> <runs>"""
import sys
from drain import *
coins, q, u = load(); s, r, f, ok = market(coins); cost = .0015
CUTS = [d for d in pd.date_range("2024-01-01", D[-1], freq="MS") if d.month in (1, 7)] + [D[-1] + pd.Timedelta("1D")]; a = D.get_loc("2023-03-01")
def multi(V):
    S = {(k, n, h): sleeve(V[k, n], h) for k, n in V for h in HS}; keys = list(S); M = np.stack([book(S[k], r, f, cost)[0] for k in keys]); o = []
    for top in (5, 20, 45, 90):
        W = np.zeros_like(r)
        for c0, c1 in zip(CUTS, CUTS[1:]):
            i = D.get_loc(c0); j = D.get_loc(c1) if c1 in D else T; m = M[:, a:i]; best = np.argsort(-(m.mean(1) / m.std(1)))[:top]
            W[i - 1:j - 1] = sum(S[keys[b]][i - 1:j - 1] for b in best) / top       # W[d] earns r[d+1]
        z = st(book(W, r, f, cost)[0]); o += [z["cagr"], z["sh"]]
    return o
base = multi(versions(q, u, ok)); print("base (cagr, Sharpe) for 5, 20, 45, 90:", base, flush=True)
rng = np.random.default_rng(int(sys.argv[1])); has = np.where(np.isfinite(u).any((0, 1)))[0]; R = []
for _ in range(int(sys.argv[2])):
    p = np.arange(len(coins)); p[has] = rng.permutation(has); R.append(multi(versions(q[:, :, p], u[:, :, p], ok))); print("run", *R[-1], flush=True)
R = np.array(R, float); print("as good or better:", dict(zip(["5 cagr", "5 sh", "20 cagr", "20 sh", "45 cagr", "45 sh", "90 cagr", "90 sh"], (R >= base).sum(0).tolist())), "of", len(R))
