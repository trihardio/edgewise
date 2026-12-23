"""Sympathy plays (one coin jumps, its closest relatives follow?) and shared shocks (whole market falls: do the over-sold residuals come back?)."""
import os; os.environ["S"] = "1"
from scan1 import *
U = G.U; o = L("open"); d = G.d; H = [4, 24, 72]; FW = {}
for h in H:
    f = np.full((N, T), np.nan, np.float32); f[:, 1:] = fwd(o, h)[:, :-1]; m = np.where(U & np.isfinite(f), f, 0).sum(0)/np.maximum((U & np.isfinite(f)).sum(0), 1)
    FW[h] = (f-G.b0*f[BTC]-G.b1*m).astype(np.float32); del f
del o
def rep(nm, lab, i, t, s):
    for h in H:
        v = FW[h][i, t]*s; ok = np.isfinite(v); v, tt = v[ok], t[ok]
        if len(v) < 40: continue
        q = pd.Series(v).groupby(d[tt]).mean(); yr = q.groupby(DYR[q.index]).mean()
        print(f"{nm:10s} {lab:28s} {h:3d}h n {len(v):6d} days {len(q):4d} mean {v.mean()*1e4:5.0f} med {np.median(v)*1e4:5.0f} daymean {q.mean()*1e4:5.0f} t {q.mean()/q.std()*np.sqrt(len(q)*min(1,24/h)):4.1f} | "+" ".join(f"{str(a)[2:]}:{b*1e4:.0f}" for a, b in yr.items()))
# followers: list rows of (follower, leader) by week, from the follower's peer list
for k, js in ((1, (.08, .15, .3)), (4, (.1, .2, .4)), (24, (.2, .4))):
    x = np.where(U, G.at(rsum(e, k)), np.nan)
    for J in js:
        for sg in (1, -1):
            hit = (x*sg >= J); prev = pd.DataFrame(hit.T).rolling(24, min_periods=1).max().shift(1).fillna(0).to_numpy().T > 0; L_, t_ = np.nonzero(hit & ~prev)
            fi, ft, fc, fx = [], [], [], []
            for l, t in zip(L_, t_):
                w = wk[t]; a, b = np.nonzero(I[w] == l); a_ok = U[a, t]; a, b = a[a_ok], b[a_ok]; fi += a.tolist(); ft += [t]*len(a); fc += R[w, a, b].tolist(); fx += (x[a, t]*sg).tolist()
            fi, ft, fc, fx = map(np.array, (fi, ft, fc, fx))
            for lab, m in ((f"{k}h {sg*J:+.2f} corr>.3", fc > .3), (f"{k}h {sg*J:+.2f} corr>.3 lagging", (fc > .3) & (fx < J/4)), (f"{k}h {sg*J:+.2f} corr>.5", fc > .5)): rep("sympathy", lab, fi[m], ft[m], sg)
            rep("leader", f"{k}h {sg*J:+.2f} itself", L_, t_, sg)
