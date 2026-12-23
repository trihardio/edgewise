"""Twin Snapback. Twins = two coins whose hourly returns correlated above c over the last L days (checked every day, only past bars). When their price ratio
is x% away from its own mean of the last n hours, buy the cheap one and sell the dear one at the next hour's open, equal dollars; leave at the
open after the ratio is back at that mean, or after `mh` hours, or when it has moved `sl`% further away. At most P pairs at once, each coin in one pair."""
from core import *
from grid import st, yrs, log
O = L("open").astype(np.float64); CL = L("close"); FU = np.nan_to_num(L("fund")).astype(np.float64); FC = np.concatenate([np.zeros((N, 1)), np.cumsum(FU, 1)], 1); LO = np.log(O); MEME = C.cls.to_numpy() == "meme"
LAST = pd.DataFrame(CL.T).ffill().to_numpy().T.astype(np.float64); OF = np.where(np.isfinite(O), O, np.concatenate([np.full((N, 1), np.nan), LAST[:, :-1]], 1)); LF = np.log(OF)   # a dead coin is closed at its last price
def pairs(L_=14, top=150, cmin=.85, keep=400):
    f = D/f"pairs_{L_}_{top}.parquet"
    if f.exists(): return pd.read_parquet(f)
    r = L("r"); U = uni(top, age=max(L_, 20)) & ~MEME[:, None]; rows = []
    for d in range(30, ND):
        m = np.flatnonzero(U[:, d]); a = r[m, (d-L_)*24:d*24]; ok = np.isfinite(a).mean(1) > .97; m, a = m[ok], np.clip(np.nan_to_num(a[ok]), -.3, .3)
        if len(m) < 5: continue
        c = np.corrcoef(a); i, j = np.nonzero(np.triu(c, 1) > cmin); v = c[i, j]; k = np.argsort(-v)[:keep]; i, j, v = i[k], j[k], v[k]; rows.append(pd.DataFrame(dict(d=d, i=m[i], j=m[j], c=v, td=np.std(a[i]-a[j], axis=1))))
    W = pd.concat(rows, ignore_index=True); W.to_parquet(f); return W
def cands(W, c, n, x, order="z", zmin=0):
    """Every (hour, pair) where the ratio stands at least x from its mean of the n opens before; the trade is at the next open."""
    W = W[W.c >= c]; out = []
    for d, g in W.groupby("d"):
        i, j = g.i.to_numpy(), g.j.to_numpy(); t0 = d*24
        if t0-n < 0 or t0+24 >= T: continue
        s = LO[i, t0-n:t0+24]-LO[j, t0-n:t0+24]; cs = np.concatenate([np.zeros((len(s), 1)), np.cumsum(s, 1)], 1); mu = (cs[:, n:n+24]-cs[:, :24])/n; z = s[:, n:]-mu; p, q = np.nonzero(np.abs(z) >= x)
        if len(p): sc = np.abs(z[p, q])/g.td.to_numpy()[p]/np.sqrt(n/2); k = sc >= zmin; p, q, sc = p[k], q[k], sc[k]; out.append(np.stack([t0+q+1, i[p], j[p], z[p, q], mu[p, q], sc if order == "z" else g.c.to_numpy()[p]], 1))
    E = np.concatenate(out); return E[np.lexsort((-E[:, 5], E[:, 0]))]
def book(E, mh=168, sl=None, P=10, k=1.0, ret=True, delay=0, frac=1.0):
    pnl = np.zeros(T+500); gro = np.zeros(T+500); busy = {}; op = []; tr = []; w = .5/P
    for t, i, j, z, mu, sc in E:
        t, i, j = int(t)+delay, int(i), int(j); op = [e for e in op if e > t]
        if len(op) >= P or busy.get(i, 0) > t or busy.get(j, 0) > t or t+mh+1 >= T: continue
        a, b = OF[i, t:t+mh+1], OF[j, t:t+mh+1]
        if not (np.isfinite(O[i, t]) and np.isfinite(O[j, t])): continue
        sg = -np.sign(z); s = LF[i, t:t+mh+1]-LF[j, t:t+mh+1]; tgt = mu+(1-frac)*z; hit = sg*(s-tgt) >= 0; h2 = hit | ((sg*(s-s[0]) <= -sl) if sl else False); q = np.flatnonzero(h2[:-1]); e = int(q[0])+1 if len(q) else mh
        g = sg*(np.diff(a[:e+1])/a[0]-np.diff(b[:e+1])/b[0])-sg*(FU[i, t+1:t+e+1]*a[1:e+1]/a[0]-FU[j, t+1:t+e+1]*b[1:e+1]/b[0]); co = (COST[i]+COST[j])*k; g[0] -= co; g[-1] -= COST[i]*k*a[e]/a[0]+COST[j]*k*b[e]/b[0]
        pnl[t:t+e] += g*w; gro[t:t+e] += 2*w; busy[i] = busy[j] = t+e; op.append(t+e); tr.append((t, i, j, sg, e, g.sum(), z, bool(len(q) and hit[q[0]])))
    r = pd.DataFrame(tr, columns="t i j s h r z back".split()); return pnl[:T].reshape(-1, 24).sum(1), gro[:T], r
def line(fam, ver, x, lo=60, pr=True):
    d, g, r = x; c, sr, dd = st(d[lo:]); s = f"{ver:44s} {c:5.1f}% SR {sr:4.2f} dd {dd:4.1f} gross {g.mean():.2f} n {len(r)}/{r.t.floordiv(24).nunique()}d {r.r.mean()*1e4:.0f}bp win {(r.r > 0).mean()*100:.0f}% | {yrs(d)}"
    if pr: print(s)
    log([(fam, ver, "", round(c, 2), round(sr, 3), round(dd, 1), len(r), f"{r.r.mean()*1e4:.0f}bp/pair days {r.t.floordiv(24).nunique()} | "+yrs(d))]); return d
if __name__ == "__main__":
    W = pairs(); print("pairs above .93/.95/.97 a day by year:", {y: tuple(int((W.d.isin(np.flatnonzero(DYR == y)) & (W.c >= c)).sum()/365) for c in (.93, .95, .97)) for y in range(2020, 2027)})
    for c in (.93, .95, .96):
        for n in (24, 72, 168):
            for x in (.025, .04): E = cands(W, c, n, x); line("twinbook", f"c{c} n{n} x{x*100:.1f} mh168 P10", book(E))
