"""Why do the event trade lists not replay as their return files?"""
from r1_books import *
days=pd.date_range('2022-01-01','2026-11-30')
for b in ('venue','team','listing','bounce','unlock'):
    E=pd.read_parquet(L+f'E_{b}.parquet'); k=S.searchsorted(pd.DatetimeIndex(E.ts),side='right')-1; ok=E.sym.isin(ix).values; cols=sorted(set(E.sym[ok])); jj={s:i for i,s in enumerate(cols)}; j=[ix[s] for s in cols]
    dW=np.zeros((len(S),len(cols)),'f4'); np.add.at(dW,(k[ok],E.sym[ok].map(jj).values),E.dw.values[ok]); w=np.zeros(len(cols)); P=np.zeros((len(S),len(cols)),'f4'); W=np.zeros(len(S)); NT=np.zeros(len(S))
    for i in range(len(S)): w=w+dW[i]; P[i]=w*(r0[i,j]-fund[i,j]); W[i]=np.abs(w).sum(); NT[i]=w.sum(); w=w*(1+r0[i,j])
    f=load(L+f'R_{b}.csv').reindex(days); c=np.bincount(k,np.abs(E.dw)*E.rate,len(S)); d=pd.Series(P.sum(1)-c,S).groupby(S.normalize()).sum().reindex(days)
    print('##',b,'corr by shift',{h:round(d.shift(h).corr(f),3) for h in(-2,-1,0,1,2)},'std',round(d.std()*100,2),round(f.std()*100,2),'corr by year',{y:round(d[str(y)].corr(f[str(y)]),2) for y in range(2022,2027)})
    print('   sum by year replay',d.groupby(d.index.year).sum().mul(100).round(0).tolist(),'file',f.groupby(f.index.year).sum().mul(100).round(0).tolist(),'gross by year',pd.Series(W,S).groupby(S.year).mean().round(2).tolist(),'net',pd.Series(NT,S).groupby(S.year).mean().round(2).tolist())
    q=(d-f); print('   worst gaps',[(str(t)[:10],round(100*d[t],1),round(100*f[t],1),cols[int(np.abs(P[S.normalize()==t].sum(0)).argmax())]) for t in q.abs().nlargest(5).index])
    lf=pd.Series(w,cols); lf=lf[lf.abs()>.004]; lt=E[E.sym.isin(lf.index)].groupby('sym').ts.max(); print('   left open',[(s,round(v,3),str(lt[s])[:10]) for s,v in lf.abs().nlargest(5).items()])
