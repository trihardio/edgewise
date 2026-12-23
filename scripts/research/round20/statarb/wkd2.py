"""Weekend Snapback as a book: from Saturday 03:00 to Sunday 20:00 UTC, when a stock/metal/oil perp has moved x or more from its Saturday 01:00 price (its own
move, or its move beyond the median perp), trade against it at the next hour's open; close Sunday 23:00 or Monday 09:00/14:00 UTC. 10 slots."""
from wkd import *
from grid import st, log
import itertools
def sim(P, ix, x, mode="dev", ex=46, slots=10, minliq=5e5, cost=.0015, h0=2, h1=43, hedge=False, types=None, side=0, cap=.4, tgt=None, delay=0):
    o, c, q, fu = (P[k].to_numpy(float) for k in ("o", "c", "qv", "fund")); S_ = list(P["o"]); ok_t = np.array([types is None or meta.get(s) in types for s in S_]); pnl = np.zeros(len(ix)); tr = []
    for k in np.flatnonzero((ix.dayofweek == 5) & (ix.hour == 1)):
        if k < 100 or k+ex+1 >= len(ix): continue
        a = o[k]; liq = np.nanmean(np.where(np.isfinite(q[k-97:k-1]), q[k-97:k-1], np.nan), 0)*24; base = np.isfinite(a) & (liq >= minliq) & ok_t; held = set()
        for h in range(h0, h1):
            t = k+h; dv = c[t-1]/a-1; m = np.nanmedian(dv[base]) if base.sum() > 5 else 0; s = dv-(m if mode == "rel" else 0); z = np.flatnonzero(base & np.isfinite(s) & (np.abs(s) >= x) & (np.abs(dv) < cap) & np.isfinite(o[min(t+delay, len(ix)-1)]) & (q[t-1] > 0))
            for i in z[np.argsort(-np.abs(s[z]))]:
                if i in held or len(held) >= slots or (side and np.sign(s[i]) != side): continue
                t1 = t+delay; e = k+ex; pth = pd.Series(o[t1:e+1, i]).ffill().to_numpy(); sg = -np.sign(s[i]); j = len(pth)-1
                if tgt is not None: b = np.flatnonzero(sg*(pth-(a[i]*(1+m*(mode == "rel"))+(1-tgt)*(pth[0]-a[i]*(1+m*(mode == "rel"))))) >= 0); b = b[b > 0]; j = int(b[0]) if len(b) else j
                g = sg*np.diff(pth[:j+1])/pth[0]-sg*np.nan_to_num(fu[t1+1:t1+j+1, i]); 
                if not len(g): continue
                g[0] -= cost; g[-1] -= cost
                if hedge: mm = np.nanmean(o[t1:t1+j+1][:, base]/o[t1][base], 1); g -= sg*np.diff(mm); g[0] -= cost/3; g[-1] -= cost/3
                pnl[t1:t1+j] += g/slots; held.add(i); tr.append((ix[k], h, S_[i], s[i], sg, j, g.sum()))
    d = pd.Series(pnl, ix).groupby(ix.floor("D")).sum(); return d, pd.DataFrame(tr, columns="w h s dev sg j r".split())
def line(v, d, r, pr=True):
    w = r.groupby("w").r.mean(); b = r.groupby("w").r.sum(); x = d.to_numpy(); f = np.flatnonzero(x != 0)[0]; c, s, dd = st(x[f:]); tot = x.sum()*100; mo = d.groupby(d.index.month).sum()*100
    if pr: print(f"{v:40s} sum {tot:5.1f}% SR {s:4.2f} dd {dd:4.1f} n {len(r)}/{len(w)}w {r.r.mean()*1e4:4.0f}bp wk {w.mean()*1e4:4.0f}(t{w.mean()/w.std()*len(w)**.5:.1f}) win {(r.r > 0).mean()*100:.0f}% | "+" ".join(f"{k}:{v:.1f}" for k, v in mo.items()))
    log([("weekend", v, "", round(tot, 2), round(s, 2), round(dd, 1), len(r), f"{r.r.mean()*1e4:.0f}bp {len(w)} weekends")])
if __name__ == "__main__":
    ix, P = load()
    for mode, x, ex in itertools.product(("dev", "rel"), (.015, .02, .03, .04, .06), (46, 56, 61)): line(f"{mode} x{x*100:.1f} exit {'sun23' if ex == 46 else 'mon09' if ex == 56 else 'mon14'}", *sim(P, ix, x, mode, ex))
