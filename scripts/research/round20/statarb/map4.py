"""After a whole-market shock: long the most oversold residuals, short the least (n a side), by shock size and window. One event per shock (48 h apart)."""
import os; os.environ["S"] = "1"
from scan1 import *
U = G.U; o = L("open"); A = np.concatenate([[0], np.cumsum(np.load(D/"alt.npy"))])[:T]; B0 = np.concatenate([[0], np.cumsum(np.nan_to_num(L("r")[BTC]))])[:T]
E_ = np.concatenate([np.zeros((N, 1)), np.cumsum(np.nan_to_num(e), 1, dtype=np.float64)], 1)[:, :T]
R_ = np.concatenate([np.zeros((N, 1)), np.cumsum(np.nan_to_num(L("r")), 1, dtype=np.float64)], 1)[:, :T]
n = 12; H = [8, 24, 72, 120]; fund = np.concatenate([np.zeros((N, 1)), np.cumsum(np.nan_to_num(L("fund")), 1, dtype=np.float64)], 1)
for k in (4, 24, 72):
    mv = np.full(T, 0.); mv[k:] = A[k:]-A[:-k]; lim = {4: (.04, .06, .09), 24: (.07, .10, .15), 72: (.12, .18, .25)}[k]
    for J in lim:
        for sg in (-1, 1):
            t_ = np.flatnonzero((mv*sg >= J) & (np.arange(T) > 2000) & (np.arange(T) < T-125)); ev = []; last = -999
            for t in t_:
                if t-last >= 48: ev.append(t); last = t
            for sig in ("resid", "rawdrop", "resid30d"):
                P = {h: [] for h in H}; yy = []
                for t in ev:
                    kk = 720 if sig == "resid30d" else k; X = (R_ if sig == "rawdrop" else E_); s = np.where(U[:, t] & np.isfinite(o[:, t]), X[:, t]-X[:, t-kk], np.nan)
                    if sig != "rawdrop": s = s/G.sig[:, t]
                    r = np.argsort(s); r = r[:np.isfinite(s).sum()]; lo, hi = r[:n], r[-n:]; yy.append(YR[t])
                    for h in H:
                        f = np.nan_to_num(o[:, min(t+h, T-1)]/o[:, t]-1, nan=-0.0)-(fund[:, t+h]-fund[:, t+1]); P[h].append((f[lo].mean()-f[hi].mean())/2)
                for h in H:
                    p = np.array(P[h])*1e4; q = pd.Series(p).groupby(np.array(yy)).mean()
                    if len(p) >= 8: print(f"k{k:3d} {sg*J:+.2f} {sig:9s} {h:3d}h ev {len(p):3d} long-oversold {p.mean():5.0f} med {np.median(p):5.0f} t {p.mean()/p.std()*len(p)**.5:4.1f} | "+" ".join(f"{str(a)[2:]}:{b:.0f}" for a, b in q.items()))
