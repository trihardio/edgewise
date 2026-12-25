"""Crowd Clock: best 115 of 1,152 index-fund versions each January (live) against all versions, one account (reviewer's rebuild.py)."""
import sys
from common import *
sys.path.insert(0, str(RES / "round21/review_etf_flows"))
import rebuild as rb
fl, oo, dt, rf, ix = rb.setup(); m = (ix >= "2011-01-01") & (ix <= "2026-12-18"); I = ix[m]
fl = fl[["index", "ndx", "spx"]]
V, W, Q, q, s, N = rb.build(fl, oo, dt, rf, ix, top=115); n = Q.shape[1]; print("versions", 2 * n, ix[0].date(), ix[-1].date())
acc = lambda q, s, c=5e-4: pd.Series(rb.book(q, s, oo, dt, rf, c), ix)[m]
out = {}
def do(name, q, s, k):
    a, b = acc(q, s), acc(q, s, 1e-3); out[name] = a
    go("crowd_clock", name + f" (exposure {(q + s)[m].mean():.2f})", k, a, b); return a
base = do("live: best 115 each January", q, s, 115)
for k in (1, 10, 300):
    w = rb.roll(V, None, ix, k); do(f"best {k} each January", (w[:, :n] * Q).sum(1), (w[:, n:] * Q).sum(1), k)
A = do("all versions", Q.mean(1) / 2, Q.mean(1) / 2, 2 * n)
half = lambda f: np.array([f(x) for x in N])
for nm, f in {"ndx flow on QQQ, spx flow on SPY": None, "spans 10, 20": lambda x: x[1] in (10, 20), "no smoothing": lambda x: x[4] == 1, "one threshold 0.5": lambda x: x[2] == .5}.items():
    if f is None: a, b = half(lambda x: x[0] == "ndx"), half(lambda x: x[0] == "spx"); k = a.sum() * 2
    else: a = b = half(f); k = 2 * a.sum()
    do(f"all with {nm} ({k})", Q[:, a].mean(1) / 2, Q[:, b].mean(1) / 2, k)
# at equal swings: exposure of the all-versions account scaled with the ratio known before each year
r = {}
W2 = pd.Series(1., ix)
bb = pd.Series(rb.book(q, s, oo, dt, rf), ix); aa = pd.Series(rb.book(Q.mean(1) / 2, Q.mean(1) / 2, oo, dt, rf), ix)
g = float(base.std() / A.std()); Z = Q.mean(1) / 2 * g; L = do(f"all scaled x{g:.2f} to the live swings", Z, Z, 2 * n)
hold = acc(np.full(len(ix), .5), np.full(len(ix), .5)); show("half QQQ half SPY held", hold); h = float(base.std() / hold.std()); show(f"the same x{h:.2f}", acc(np.full(len(ix), .5 * h), np.full(len(ix), .5 * h)))
b = pd.Series(rf.to_numpy() * dt, ix)[m]; X = (oo.fillna(0).to_numpy() - (rf.to_numpy() * dt)[:, None])[m]
for k in ("live: best 115 each January", "all versions", f"all scaled x{g:.2f} to the live swings"):
    B, T = rb.ols(out[k].to_numpy() - b.to_numpy(), X); print(k, "alpha a year %.2f t %.2f" % (B[0], T[0]), "beta", B[1:].round(2))
print("all - live, points a year, t:", diff_t(A, base), "scaled:", diff_t(L, base)); pd.DataFrame(out).to_parquet(H / "data/crowd.parquet")
