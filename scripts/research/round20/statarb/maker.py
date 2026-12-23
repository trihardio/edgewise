"""Resting orders with the adverse selection counted: every change of the book is a limit order placed at the grid hour, `off` below (above) the
open; it fills only when a later hour of the window trades through it by `eps`; what does not fill is not traded. Fee 0.02% a side."""
from book import *
def windows(G, hrs):
    lo, hi = L("low", "r"), L("high", "r"); a = np.full((N, G.G), np.nan, np.float32); b = a.copy()
    for i in range(N):
        l, h = np.asarray(lo[i]), np.asarray(hi[i]); w = np.lib.stride_tricks.sliding_window_view(np.concatenate([l, np.full(hrs-1, np.nan)]), hrs)[G.g]; v = np.lib.stride_tricks.sliding_window_view(np.concatenate([h, np.full(hrs-1, np.nan)]), hrs)[G.g]
        a[i] = np.fmin.reduce(w, 1); b[i] = np.fmax.reduce(v, 1)
    o = L("open", "r")[:, G.g]; return a/o-1, b/o-1       # lowest and highest price of the window relative to the open
def run_maker(G, W, LO, HI, off=.0005, eps=.0005, fee=.0002, minw=.001, cross=False):
    """cross=True: orders still open at the end of the window are not chased; coins that leave the universe are closed by market order."""
    r = np.nan_to_num(G.ret); h = np.zeros(N); out = np.zeros((4, G.G)); W = np.nan_to_num(W)
    for t in range(G.G):
        d = W[:, t]-h; d = np.where((np.abs(d) < minw) & (W[:, t] != 0), 0, d); gone = (W[:, t] == 0) & (h != 0)
        buy = (d > 0) & (LO[:, t] < -off-eps); sel = (d < 0) & (HI[:, t] > off+eps); f = np.where((buy | sel) & ~gone, d, 0); px = np.where(buy, 1-off, 1+off); tk = np.where(gone, d, 0)
        keep = h+tk; new = f; pnl = keep@r[:, t]+(new*((1+r[:, t])/px-1)).sum(); fn = (keep+new)@G.fp[:, t]; cst = np.abs(new).sum()*fee+np.abs(tk)@COST
        out[:, t] = pnl-fn-cst, np.abs(d).sum(), np.abs(new).sum()+np.abs(tk).sum(), -fn; h = (keep+new)*(1+r[:, t])/(1+pnl-fn-cst)
    return out
def showm(G, fam, ver, W, LO, HI, a=2021, pr=True, **k):
    o = run_maker(G, W, LO, HI, **k); d = G.daily(o[0]); f = np.flatnonzero(np.abs(np.nan_to_num(W)).sum(0) > 0)[0]//(24//G.S); c, sr, dd = st(d[f:]); tv = o[2].sum()/len(d[f:])*365; fill = o[2].sum()/max(o[1].sum(), 1e-9)
    if pr: print(f"{ver:44s} net {c:6.1f} SR {sr:5.2f} dd {dd:3.0f} turn {tv:5.0f} filled {fill*100:3.0f}% | {yrs(d, a)}")
    log([(fam, ver, "", round(c, 2), round(sr, 3), round(dd, 1), round(tv), yrs(d, a))]); return d
if __name__ == "__main__":
    P = np.load(D/"pred_ridge.npz"); z = np.load(D/"Y.npz"); ii, gg = z["i"].astype(int), z["g"]; G = Grid(8, 100); LO, HI = windows(G, 8); L2, H2 = windows(G, 2)
    for h in (0, 1, 2):
        s = put(G, P["i1_l10000"][:, h], ii, gg); W0 = neutral(G, s)
        for hl in (0, 2, 6):
            W = pd.DataFrame(W0.T).ewm(halflife=hl, adjust=False).mean().to_numpy(np.float32).T*G.U if hl else W0
            for off in (.0005, .002, .005): showm(G, "maker1", f"y{(8,24,72)[h]} hl{hl} off{off*1e4:.0f} win8", W, LO, HI, off=off)
            showm(G, "maker1", f"y{(8,24,72)[h]} hl{hl} off5 win2", W, L2, H2, off=.0005)
