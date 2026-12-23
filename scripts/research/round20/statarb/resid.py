"""Residuals: each coin's hourly log return on BTC and on an equal-weight altcoin index (top 60), betas from the last 30 days, refreshed daily."""
from core import *
W = 720
c = L("close"); o = L("open"); q = L("qv")
save("dqv", np.nan_to_num(q).reshape(N, ND, 24).sum(2)); save("dopen", o[:, ::24]); save("dclose", c[:, 23::24]); del q
r = np.full((N, T), np.nan, np.float32); r[:, 1:] = np.log(c[:, 1:]/c[:, :-1]); r[:, 0] = 0; del c
bad = np.abs(r) > 1.2; print("hourly moves above e^1.2:", int(bad.sum()), [(SYM[i], str(idx[t])[:13], round(float(r[i, t]), 2)) for i, t in zip(*np.nonzero(bad))][:12])
save("r", r)
U = uni(60); u = np.repeat(U, 24, 1); u[BTC] = u[ETH] = False
k = u & np.isfinite(r); alt = np.where(k, np.clip(r, -.5, .5), 0).sum(0)/np.maximum(k.sum(0), 1); btc = np.nan_to_num(r[BTC])
print("alts in index by year", pd.Series(k.sum(0)).groupby(YR).mean().round(0).to_dict())
np.save(D/"alt.npy", alt.astype(np.float64)); del u, k
f = np.stack([btc, alt]).astype(np.float64); day_end = np.arange(ND)*24-1  # last hour known before day d
def cs(x): return np.concatenate([np.zeros(x.shape[:-1]+(1,)), np.cumsum(x, -1, dtype=np.float64)], -1)
B = np.full((2, N, ND), np.nan, np.float32); B1 = np.full((N, ND), np.nan, np.float32)
e = np.full((N, T), np.nan, np.float32); s = np.full((N, ND), np.nan, np.float32)
hi = np.arange(ND)*24; lo = np.maximum(hi-W, 0)
for i in range(N):
    x = np.clip(r[i].astype(np.float64), -.5, .5); ok = np.isfinite(x); x = np.where(ok, x, 0); g = f*ok
    w = lambda a: (lambda z: z[hi]-z[lo])(cs(a))
    n = w(ok.astype(float)); sb, sa, sx = w(g[0]), w(g[1]), w(x); nn = np.maximum(n, 1)
    bb, aa, ab, bx, ax, xx = w(g[0]**2)-sb**2/nn, w(g[1]**2)-sa**2/nn, w(g[0]*g[1])-sa*sb/nn, w(g[0]*x)-sb*sx/nn, w(g[1]*x)-sa*sx/nn, w(x*x)-sx**2/nn
    ab, bb1, aa1 = ab, bb+.05*bb, aa+.05*aa
    det = np.maximum(bb1*aa1-ab*ab, 1e-18); b0 = (aa1*bx-ab*ax)/det; b1 = (bb1*ax-ab*bx)/det
    v = (xx-2*b0*bx-2*b1*ax+b0*b0*bb+b1*b1*aa+2*b0*b1*ab)/nn; good = n >= 240
    B[0, i], B[1, i] = np.where(good, b0, np.nan), np.where(good, b1, np.nan); B1[i] = np.where(good, bx/np.maximum(bb, 1e-18), np.nan); s[i] = np.where(good, np.sqrt(np.maximum(v, 0)), np.nan)
    e[i] = r[i]-np.repeat(B[0, i], 24)*f[0]-np.repeat(B[1, i], 24)*f[1]
save("beta", B); save("beta_btc", B1); save("e", e); save("se", s)
print("median hourly residual vol by year", pd.Series(np.nanmedian(np.where(U, s, np.nan), 0)).groupby(DYR).mean().round(4).to_dict())
print("median beta to alt index", pd.Series(np.nanmedian(np.where(U, B[1], np.nan), 0)).groupby(DYR).mean().round(2).to_dict())
