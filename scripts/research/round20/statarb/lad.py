"""Improve the net: (1) if fewer than nmin orders filled in the same 15 minutes it is that coin's own trouble: leave after H1 bars; (2) several depths at once."""
from nets import *
from nets import net as _n
def counts(m, top=100):
    a = pick(1, m, top); e = E0.iloc[a]; return e.t.map(e.t.value_counts()).to_numpy(), a
def net2(m, H, H1=1, nmin=6, top=100, w=None, k=1.0, tp=None, thru=.001, lows=False):
    n, a = counts(m, top); e = E0.iloc[a]; w = 1/top if w is None else w; pnl = np.zeros(T4+200); low = np.zeros(T4+200); busy = np.zeros(N, int); rows = []
    t_, i_, v_, mv = e.t.to_numpy(), e.i.to_numpy(), e.v.to_numpy(), e.move.to_numpy(); f1, f4, f24 = e.fn1.to_numpy(), e.fn4.to_numpy(), e.fn24.to_numpy()
    for q in range(len(a)):
        t, i = t_[q], i_[q]
        if busy[i] > t or mv[q]*v_[q] < m*v_[q]+thru: continue
        h = H if n[q] >= nmin else H1; p = np.asarray(P0[a[q]]); f = 1-m*v_[q]; x = p[:h+1, 0].astype(float); j, mk = h, False
        if tp is not None:
            z = np.flatnonzero(p[:h, 1] >= (f+tp*(1-f))*1.001)
            if len(z): j, mk = int(z[0])+1, True; x = np.append(x[:j], f+tp*(1-f))
        g = np.diff(np.append(1., x[:j+1]/f))*w; g[0] -= .0002*k*w; fu = (f1[q] if j <= 4 else f4[q]*j/16 if j <= 16 else f24[q]*j/96); g[-1] -= ((.0002 if mk else COST[i])*k*x[j]/f+fu)*w
        pnl[t:t+len(g)] += g; lo = np.minimum(np.append(1-mv[q]*v_[q], p[:len(g)-1, 2])/f-1, 0); low[t:t+len(g)] += lo*w; busy[i] = t+1+j; rows.append((t, i, j, g.sum()/w, n[q]))
    return pnl[:T4].reshape(-1, 96).sum(1), low[:T4], pd.DataFrame(rows, columns="t i j r n".split())
def show(fam, ver, d, low, r, pr=True):
    c, sr, dd = st(d[60:]); g = r.t.floordiv(96).nunique(); s = f"{ver:36s} {c:5.1f}% SR {sr:4.2f} dd {dd:4.1f} wd {d.min()*100:5.1f} low {low.min()*100:4.0f} n {len(r)}/{g}d {r.r.mean()*1e4:.0f}bp win {(r.r > 0).mean()*100:.0f}% | {yrs(d)}"
    if pr: print(s)
    log([(fam, ver, "", round(c, 2), round(sr, 3), round(dd, 1), len(r), f"mean {r.r.mean()*1e4:.0f}bp days {g} low {low.min()*100:.0f}% | "+yrs(d))])
def ladder(ms, **k):
    x = [net2(m, w=1/k.get("top", 100)/len(ms), **k) for m in ms]; return sum(a[0] for a in x), sum(a[1] for a in x), pd.concat([a[2] for a in x])
if __name__ == "__main__":
    for m in (5, 7, 10):
        for nm in (1, 3, 6, 12):
            for H in (16, 48): show("net2", f"m{m} H{H/4:.0f}h nmin{nm}", *net2(m, H, 1, nm))
    for ms in ((5, 10), (7, 14), (5, 7, 10, 14), (7, 10, 14, 20), (10, 14, 20)):
        for H in (16, 48): show("ladder", f"{'/'.join(map(str, ms))} H{H/4:.0f}h nmin6", *ladder(ms, H=H))
