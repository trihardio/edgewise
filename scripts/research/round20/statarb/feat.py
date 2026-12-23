"""Relative-value facts for every tradable coin on an 8-hour grid, all from bars closed before the grid hour. Rows in data/X.npy, names in data/X.txt."""
import os; os.environ["S"] = os.environ.get("S", "8")
from scan1 import *
S = G.S; tag = "" if S == 8 else str(S); UA = G.Uall; ii, gg = np.nonzero(G.U & np.isfinite(G.sig) & (G.g > 24*75)[None]); o_ = np.argsort(gg, kind="stable"); ii, gg = ii[o_], gg[o_]; X, names = [], []
def rank(x):
    x = pd.DataFrame(np.where(UA, x, np.nan)); return ((x.rank(axis=0, pct=True)-.5).fillna(0).to_numpy(np.float32))
def add(nm, x, rk=True): X.append((rank(x) if rk else np.nan_to_num(x))[ii, gg].astype(np.float32)); names.append(nm)
def add2(nm, x): add(nm, x); p = peer(np.where(np.isfinite(x), x, np.nan), 10); add("p_"+nm, p); return p
own, prs = {}, {}
for k in (1, 4, 8, 24, 72, 168, 336, 720):
    x = G.at(rsum(e, k)); q = G.sig*np.sqrt(k); own[k] = x; add(f"r{k}", x/q); p = peer(x, 10); prs[k] = p; add(f"p_r{k}", p/q); add(f"gap{k}", (p-x)/q)
    if k in (8, 24, 72): add(f"lead{k}", peer(x, 15, True)/q)
qv, tk = L("qv"), L("taker")
for k in (4, 24, 72, 168): add2(f"tk{k}", G.at(((2*rsum(tk, k)/np.maximum(rsum(qv, k), 1)-1)).astype(np.float32)))
del tk
add2("volup24", G.at(rsum(qv, 24).astype(np.float32))/np.maximum(np.repeat(dq, 24//S, 1), 1)); add2("volup4", G.at(rsum(qv, 4).astype(np.float32))/np.maximum(np.repeat(dq, 24//S, 1), 1)); add("size", np.repeat(dq, 24//S, 1)); del qv
fu = L("fund")
for k in (24, 72, 168): x = G.at(rsum(fu, k).astype(np.float32)); p = add2(f"fu{k}", x); 
add("fugap", G.at(rsum(fu, 72).astype(np.float32))-peer(G.at(rsum(fu, 72).astype(np.float32)), 10)); del fu
e2 = np.nan_to_num(e)**2; v24 = G.at(np.sqrt(rsum(e2, 24)/24).astype(np.float32)); v7 = G.at(np.sqrt(rsum(e2, 168)/168).astype(np.float32)); del e2
add2("vol", G.sig); add("vr24", v24/G.sig); add("vr7", v7/G.sig); add("beta_alt", G.b1); add("beta_btc", G.b0)
c = L("close"); hi = np.full((N, G.G), np.nan, np.float32); mx = hi.copy(); lo = hi.copy(); ss = hi.copy(); hi7 = hi.copy()
for i in range(N):
    s = pd.Series(c[i]); a = lambda z: np.concatenate([[np.nan], z.to_numpy()[G.g[1:]-1]])
    hi[i] = a(s/s.rolling(720, min_periods=240).max()); hi7[i] = a(s/s.rolling(168, min_periods=100).max()); lo[i] = a(s/s.rolling(720, min_periods=240).min()); ee = pd.Series(e[i]); mx[i] = a(ee.rolling(720, min_periods=240).max())
    f = ee.rolling(S).sum().to_numpy(); m = np.zeros(T); n = np.zeros(T)     # same time of day, last 10 days: move of the coming S hours on earlier days
    for j in range(1, 11):
        z = np.full(T, np.nan); z[:T-S] = f[S:]; z = np.concatenate([np.full(24*j, np.nan), z[:-24*j]]); k = np.isfinite(z); m[k] += z[k]; n += k
    ss[i] = np.where(n > 5, m/np.maximum(n, 1), np.nan)[G.g]
add("hi30", hi); add("hi7", hi7); add("lo30", lo); add("max30", mx); add("tod", ss/G.sig)
ag = np.cumsum(L("dqv") > 0, 1); add("age", np.repeat(ag, 24//S, 1).astype(np.float32)); tc = np.where(I[:, :, 0] >= 0, R[:, :, :5].mean(2), np.nan); add("tight", tc[wk].T)
A = np.load(D/"alt.npy"); a = lambda k: np.concatenate([[0], rsum(A[None], k)[0][G.g[1:]-1]]); b = lambda k: np.concatenate([[0], rsum(L("r")[BTC][None], k)[0][G.g[1:]-1]])
disp = np.nanstd(np.where(UA, own[24], np.nan), 0); MK = {"m_alt24": a(24)/.05, "m_alt72": a(72)/.09, "m_alt720": a(720)/.25, "m_btc24": b(24)/.03, "m_disp": np.nan_to_num(disp/.05)-1, "m_br": np.nanmean(np.where(UA, hi > .85, np.nan), 0)*2-1}
for k, v in MK.items(): add(k, np.broadcast_to(np.clip(v, -3, 3).astype(np.float32), (N, G.G)), False)
np.save(D/f"X{tag}.npy", np.stack(X, 1)); (D/f"X{tag}.txt").write_text("\n".join(names), encoding="utf-8")
o = L("open"); fc = np.concatenate([np.zeros((N, 1)), np.cumsum(np.nan_to_num(L("fund")), 1, dtype=np.float64)], 1); last = pd.DataFrame(c.T).ffill().to_numpy().T; Y = []
for h in (8, 24, 72):
    t1 = np.minimum(G.g+h, T-1); p1 = np.where(np.isfinite(o[:, t1]), o[:, t1], last[:, t1]); f = (p1/o[:, G.g]-1).astype(np.float32); f[:, G.g+h > T-1] = np.nan
    f = f-(fc[:, np.minimum(G.g+h+1, T)]-fc[:, G.g+1]).astype(np.float32); m = np.nanmean(np.where(UA, f, np.nan), 0); Y.append((f-G.b0*f[BTC]-G.b1*m)[ii, gg])
np.savez(D/f"Y{tag}.npz", Y=np.stack(Y, 1).astype(np.float32), i=ii.astype(np.int16), g=gg.astype(np.int32)); print(len(ii), len(names), names)
