"""Resting-order net: every 15 minutes a buy order m hourly volatilities under each coin's price; portfolio with one position a coin."""
from core import *
from grid import st, yrs, log
E0 = pd.read_parquet(D/"events15.parquet"); P0 = np.load(D/"paths15.npy", mmap_mode="r"); b15 = np.load(D/"btc15.npy").astype(float); T4 = T*4
def pick(sd, m, top, thru=.001, q=None):
    a = ((E0.sd == sd) & ~E0.meme & (E0.rk <= top) & (E0.move*E0.v >= m*E0.v+thru)).to_numpy().copy()
    if q is not None: a &= q
    return np.flatnonzero(a)
def net(sd, m, H, top=100, w=None, hedge=False, k=1.0, thru=.001, q=None, tp=None, sl=None, delay=0, dcap=None, ret=False):
    """w = weight of one order (default 1/top, so that every order filling at once is 1x). tp = share of the fall won back at which a resting
    exit fills (maker). sl = extra adverse move (in m*v units) at which the trade is closed at market at the next open."""
    a = pick(sd, m, top, thru, q); e = E0.iloc[a]; w = 1/top if w is None else w; pnl = np.zeros(T4+200); busy = np.zeros(N, int); rows = []
    t_, i_, v_ = e.t.to_numpy(), e.i.to_numpy(), e.v.to_numpy(); beta = np.clip(np.nan_to_num(L("beta_btc", "r")[i_, t_//96], nan=1), 0, 2.5); f4 = (e.fn4 if H <= 16 else e.fn24).to_numpy()*(H/16 if H <= 16 else H/96)
    for n in range(len(a)):
        t, i = t_[n], i_[n]
        if busy[i] > t: continue
        p = np.asarray(P0[a[n]]); f = 1-sd*m*v_[n]; x = p[:H+1, 0].astype(float); j = H; mk = False; px = x[H]
        if tp is not None or sl is not None:
            for z in range(H):
                if tp is not None and (p[z, 1] >= f+tp*(1-f)+1e-3 if sd > 0 else p[z, 2] <= f-tp*(f-1)-1e-3): j, mk, px = z+1, True, f+tp*(1-f); break
                if sl is not None and sd*(p[z, 0]/f-1) < -sl*m*v_[n]: j, px = z, x[z]; break
        m2m = np.append(x[:j], px)/f if j > 0 else np.array([px/f]); g = sd*np.diff(np.append(1.0, m2m))*w; g[0] -= .0002*k*w; g[-1] -= (.0002 if mk else COST[i])*k*w*px/f+sd*f4[n]*w*(j/max(H, 1))
        if hedge:
            bb = b15[t+1:t+1+len(g)]; h = -sd*w*beta[n]*np.diff(bb)/bb[0] if len(bb) > 1 else np.zeros(0); g[1:1+len(h)] += h; c_ = w*beta[n]*COST[BTC]*k*(len(h) > 0); g[0] -= c_; g[-1] -= c_
        pnl[t+1:t+1+len(g)] += g; busy[i] = t+1+j; rows.append((t, i, j, g.sum()/w))
    d = pnl[:T4].reshape(-1, 96).sum(1); r = pd.DataFrame(rows, columns="t i j r".split()); return (d, r) if ret else d
def line(fam, ver, d, r, a=2020, pr=True, lo=60):
    c, sr, dd = st(d[lo:]); g = r.groupby(r.t//96).r.mean(); s = f"{ver:40s} {c:6.1f}% SR {sr:5.2f} dd {dd:4.1f} worst day {d.min()*100:5.1f} n {len(r)} days {len(g)} mean {r.r.mean()*1e4:.0f}bp win {(r.r > 0).mean()*100:.0f}% | {yrs(d, a)}"
    if pr: print(s)
    log([(fam, ver, "", round(c, 2), round(sr, 3), round(dd, 1), len(r), f"mean {r.r.mean()*1e4:.0f}bp days {len(g)} | "+yrs(d, a))]); return d
if __name__ == "__main__":
    for m in (3.5, 5, 7, 10, 14):
        for H in (1, 4, 16, 48): line("net buy", f"m{m} H{H/4}h top100", *net(1, m, H, ret=True))
