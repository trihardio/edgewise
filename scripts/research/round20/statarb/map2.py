"""Peer shocks: a coin's peers moved a lot (residual), the coin did or did not. Hedged forward return of the coin, entry at the next open, 2-hour grid."""
import os; os.environ["S"] = "2"
from scan1 import *
o = L("open"); U = G.U; day = G.d; y = G.y
def hedged(h):
    f = fwd(o, h)[:, G.g-1]; f[:, 0] = np.nan; m = np.where(U & np.isfinite(f), f, 0).sum(0)/np.maximum((U & np.isfinite(f)).sum(0), 1)
    return (f-G.b0*f[BTC]-G.b1*m).astype(np.float32)
H = [2, 8, 24, 72]; FW = {h: hedged(h) for h in H}; del o
rows = []
def cell(nm, k, lab, m, sgn):
    for h in H:
        w = FW[h]; mm = m & np.isfinite(w); 
        if mm.sum() < 60: continue
        i, t = np.nonzero(mm); v = w[i, t]*sgn[i, t]; dd = pd.Series(v).groupby(day[t]).mean(); yr = dd.groupby(DYR[dd.index]).mean()
        rows.append((nm, k, lab, h, len(v), len(dd), v.mean()*1e4, np.clip(v, -.3, .3).mean()*1e4, dd.mean()*1e4, dd.mean()/dd.std()*np.sqrt(len(dd)*min(1, 24/h)), " ".join(f"{str(a)[2:]}:{b*1e4:.0f}" for a, b in yr.items())))
for k in (1, 4, 12, 24):
    x = np.where(U, G.at(rsum(e, k)), np.nan); p = peer(x, 8)
    s = np.sign(p); lag = (p-x)*s; ap = np.abs(p); sc = G.sig*np.sqrt(k)
    for a, b in ((.02, .03), (.03, .05), (.05, .08), (.08, .12), (.12, 9)):
        m = (ap >= a) & (ap < b) & np.isfinite(x)
        cell("peer all", k, f"{a}-{b}", m, s); cell("lagging", k, f"{a}-{b}", m & (x*s < .3*ap), s); cell("in step", k, f"{a}-{b}", m & (x*s >= .3*ap) & (x*s < 1.5*ap), s); cell("ahead", k, f"{a}-{b}", m & (x*s >= 1.5*ap), s)
        cell("lag up", k, f"{a}-{b}", m & (x*s < .3*ap) & (s > 0), s); cell("lag down", k, f"{a}-{b}", m & (x*s < .3*ap) & (s < 0), s)
Q = pd.DataFrame(rows, columns="kind k peer h n days mean wmean dmean t years".split()); Q.to_parquet(D/"map2.parquet")
