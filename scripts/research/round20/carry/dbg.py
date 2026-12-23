import eng as E, numpy as np
V=["bn","by","hl"]
A=E.pairs([(a,b) for a in V for b in V if a!=b])
g=A["gain"]; print("inf",np.isinf(g).sum(),"nan",np.isnan(g).mean(), "abs>.3",(np.abs(np.nan_to_num(g))>.3).sum(), "with ok",((np.abs(np.nan_to_num(g))>.1)&A["ok"]).sum())
i,j=np.where((np.abs(np.nan_to_num(g))>.1)&A["ok"]); print([(str(E.IDX[a].date()),A["name"][b],round(float(g[a,b]),2)) for a,b in zip(i,j)][:40])
F=E.feats(A); print(np.isinf(F).sum((0,1)))
ok=A["ok"]&np.isfinite(F).all(-1); print(ok.sum()); s=E.IDX.get_indexer([E.pd.Timestamp("2022-01-01",tz="UTC")])[0]; q=ok.copy(); q[s:]=False; M=F[q].astype(float); print(M.shape, M.std(0).round(2), M.mean(0).round(2))
p,w=E.fit_pairs(A,F,7); print(w.isna().sum())
