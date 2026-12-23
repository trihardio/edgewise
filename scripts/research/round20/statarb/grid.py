"""Book engine on a grid of S hours. Weights decided on bars closed before the grid hour, traded at that hour's open, held to the next grid
hour, real funding, taker fee plus slippage on every change (price drift included). A coin that dies is closed at its last traded price."""
from core import *
import csv
class Grid:
    def __init__(self, S=8, top=100, minqv=2e6, delay=0, meme=False):
        self.S, self.g = S, np.arange(0, T, S); g = self.g; G = len(g); self.G = G
        o = L("open", "r"); c = L("close", "r"); fu = L("fund", "r"); ret = np.full((N, G), np.nan, np.float32); fp = np.zeros((N, G), np.float32)
        for i in range(N):
            oo = np.asarray(o[i]); cc = np.asarray(c[i]); p0 = oo[np.minimum(g+delay, T-1)]; ff = pd.Series(cc).ffill().to_numpy()
            p1 = np.append(p0[1:], np.nan); last = ff[np.minimum(g+S+delay, T)-1]; p1 = np.where(np.isfinite(p1), p1, last); ret[i] = p1/p0-1
            k = np.concatenate([[0], np.cumsum(np.nan_to_num(np.asarray(fu[i])), dtype=np.float64)]); fp[i] = k[np.minimum(g+S+1, T)]-k[np.minimum(g+1, T)]
        self.ret, self.fp = ret, fp; self.d = g//24; self.U = np.repeat(uni(top, minqv=minqv), 24//S, 1)[:, :G] & np.isfinite(ret); self.Uall = self.U.copy(); self.U &= meme | (C.cls.to_numpy() != "meme")[:, None]; self.y = YR[g]
        self.sig = np.repeat(L("se"), 24//S, 1); b = L("beta"); self.b0, self.b1 = np.repeat(b[0], 24//S, 1), np.repeat(b[1], 24//S, 1); self.bb = np.repeat(L("beta_btc"), 24//S, 1)
    def at(self, x):
        """Value of an hourly series known at each grid hour (the bar before it)."""
        a = np.full((x.shape[0], self.G), np.nan, np.float32); a[:, 1:] = x[:, self.g[1:]-1]; return a
    def run(self, W, k=1.0, cost=None):
        """W[N,G] target weights -> per-step net return, gross return, turnover, funding."""
        W = np.nan_to_num(W); r = np.nan_to_num(self.ret); co = COST if cost is None else cost
        prev = np.zeros(N); out = np.zeros((4, self.G))
        for t in range(self.G):
            w = W[:, t]; tr = np.abs(w-prev); gr = float(w@r[:, t]); fn = float(w@self.fp[:, t]); cst = float(tr@co)*k
            out[:, t] = gr-fn-cst, gr, tr.sum(), -fn; prev = w*(1+r[:, t])/(1+gr-fn-cst)
        return out
    def ls(self, S, n=15, iv=True, U=None, hl=0, gross=1.0):
        """Long the n highest, short the n lowest, half the gross each side, inverse residual volatility inside a side; hl = weight smoothing in steps."""
        U = self.U if U is None else U; s = np.where(U, S, np.nan); r = pd.DataFrame(s).rank(axis=0, method="first").to_numpy(); m = np.isfinite(s).sum(0)
        q = 1/np.clip(self.sig, .002, None) if iv else np.ones_like(s); lo = np.where(r <= n, q, 0); hi = np.where(r > m-n, q, 0); ok = m >= 2.5*n
        W = np.nan_to_num(hi/np.maximum(np.nansum(hi, 0), 1e-9)-lo/np.maximum(np.nansum(lo, 0), 1e-9))*ok*gross/2
        if hl: W = pd.DataFrame(W.T).ewm(halflife=hl, adjust=False).mean().to_numpy().T*self.U
        return W.astype(np.float32)
    def daily(self, x): return (1+pd.Series(x)).groupby(self.d).prod().to_numpy()-1
def st(x):
    x = np.asarray(x); eq = np.cumprod(1+x); return (eq[-1]**(365/len(x))-1)*100, x.mean()/max(x.std(), 1e-12)*365**.5, (1-eq/np.maximum.accumulate(np.maximum(eq, 1))).max()*100
def yrs(x, a=2020): return " ".join(f"{str(y)[2:]}:{(np.prod(1+x[DYR == y])-1)*100:+.0f}" for y in range(a, 2027))
def log(rows, name="trials.csv"):
    p = HERE/name; new = not p.exists()
    with p.open("a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new: w.writerow(["family", "version", "gross_pct_yr", "net_pct_yr", "sharpe_net", "maxdd", "turnover_yr", "years"])
        w.writerows(rows)
def show(G, fam, ver, W, a=2020, k=1.0, pr=True):
    o = G.run(W, k); d = G.daily(o[0]); gd = G.daily(o[1]); f = np.flatnonzero(np.abs(np.nan_to_num(W)).sum(0) > 0)[0]//(24//G.S); x, gx = d[f:], gd[f:]
    c, sr, dd = st(x); gc, gs, _ = st(gx); tv = o[2].sum()/len(x)*365
    if pr: print(f"{fam:10s} {ver:34s} gross {gc:6.1f} (SR {gs:5.2f}) net {c:6.1f} SR {sr:5.2f} dd {dd:4.0f} turn/yr {tv:5.0f} | {yrs(d, a)}")
    log([(fam, ver, round(gc, 2), round(c, 2), round(sr, 3), round(dd, 1), round(tv), yrs(d, a))]); return d
