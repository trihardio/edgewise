"""Every hour where a coin's sector moved at least 2.5% (correlation-weighted residual of its 8 closest peers) over 1, 2, 4 or 8 hours, with facts known then."""
from core import *
U = uni(100); z = np.load(D/"peers.npz"); I, R = z["I"][:, :, :8], np.clip(z["R"][:, :, :8], 0, None); e = L("e"); r = L("r"); se = L("se"); qv = L("qv"); dq = pd.DataFrame(L("dqv").T).rolling(14, min_periods=5).median().shift(1).to_numpy().T
alt = np.load(D/"alt.npy"); rows = []
for k in (1, 2, 4, 8):
    x = rsum(e, k).astype(np.float32); x[~np.isfinite(e)] = np.nan; rr = rsum(r, k).astype(np.float32); q = rsum(qv, k).astype(np.float32)
    for j in range(I.shape[0]):
        a = np.flatnonzero(I[j, :, 0] >= 0)
        if not len(a): continue
        h0, h1 = j*168, min((j+1)*168, T-1); ids = I[j, a]; w = R[j, a][:, :, None]; y = x[ids, h0:h1]; ok = np.isfinite(y)&(w > 0); ww = w*ok; s = ww.sum(1); p = np.where(s > .15, (ww*np.nan_to_num(y)).sum(1)/np.maximum(s, 1e-9), 0)
        m = (np.abs(p) >= .025) & np.isfinite(x[a, h0:h1]) & np.repeat(U[a, h0//24:(h1+23)//24], 24, 1)[:, :h1-h0]
        c, t = np.nonzero(m)
        if not len(c): continue
        i = a[c]; hh = h0+t; sg = np.sign(p[c, t]); mv = (np.nan_to_num(y)[c, :, t]*sg[:, None] > .02).sum(1); mx = np.max(np.nan_to_num(y)[c, :, t]*sg[:, None], 1)
        rows.append(pd.DataFrame(dict(k=k, t=hh+1, i=i, p=p[c, t], x=x[i, hh], raw=rr[i, hh], n_moved=mv, top=mx, corr=R[j, i].mean(1), sig=se[i, hh//24], qr=q[i, hh]/np.maximum(dq[i, hh//24]*k/24, 1), alt24=[alt[max(v-23, 0):v+1].sum() for v in hh], altk=[alt[max(v-k+1, 0):v+1].sum() for v in hh])))
E_ = pd.concat(rows); E_["meme"] = (C.cls.to_numpy() == "meme")[E_.i]; E_.to_parquet(D/"cand.parquet", index=False)   # t = first hour one can trade
print(E_.groupby("k").size().to_dict(), "events hours with |p|>=5%:", E_[E_.p.abs() >= .05].groupby("k").size().to_dict())
