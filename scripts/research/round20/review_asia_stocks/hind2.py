"""the six facts were picked after the lab had seen 2012-2026. Here every January the facts too are picked on earlier months only, from all 16 the lab had on the table."""
from core import *; import warnings; warnings.simplefilter('ignore')
b,y0,c0=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); from dead import fm; A=panel(b,extra_rev=fm()); G=facts(A); U,_=scores(A,G); Rr=returns(A); r=Rr[0]; yr=pd.to_datetime(A['ent']).year.values
R,PY=pd.DataFrame(A['rev']),pd.DataFrame(A['py']); yoy=(R/PY-1).where(PY>0); q,q1=R.rolling(3).sum(),PY.rolling(3).sum(); y3=(q/q1-1).where(q1>0); y12=(R.rolling(12).sum()/PY.rolling(12).sum()-1)
F=dict(y3=y3,y12=y12,acc=y3-y3.shift(3),acc12=y3-y12,rec3=q/q.shift(1).rolling(24,min_periods=12).max(),nrec=(R>=R.rolling(24,min_periods=13).max()).rolling(6).sum(),stab=-yoy.rolling(12,min_periods=8).std())
per={p:i for i,p in enumerate(A['per'])}; idx=np.array([per.get(str(pd.Period(f)-1),-1) for f in A['fms']]); G.update({k:np.where((idx>=0)[:,None],v.values[idx],np.nan) for k,v in F.items()})
L=np.log(np.where(A['C']>0,A['C'],np.nan))+A['adjs']
for k in(1,12): m=np.full(L.shape,np.nan); m[k:]=np.exp(L[k:]-L[:-k])-1; G[f'mom{k}']=m
G['small']=-np.log(np.where(A['V']>0,A['V'],np.nan)); G={k:v for k,v in G.items() if v is not None}
rk={k:rank(np.where(np.isfinite(v),v,np.nan),U) for k,v in G.items()}; rr=rank(r,U&np.isfinite(r))
def ic(x):
    o=np.full(len(x),np.nan)
    for t in range(len(x)):
        k=np.isfinite(x[t])&np.isfinite(rr[t])
        if k.sum()>60: o[t]=np.corrcoef(x[t,k],rr[t,k])[0,1]
    return o
IC={k:ic(v) for k,v in rk.items()}; print(b,'all-years t of each fact',{k:round(np.nanmean(v)/np.nanstd(v)*np.isfinite(v).sum()**.5,1) for k,v in sorted(IC.items(),key=lambda z:-np.nanmean(z[1]))})
for n in(4,6):
    out=np.full(A['T'],np.nan)
    for Y in range(c0,2027):
        tr=yr<Y; t={k:np.nanmean(v[tr])/np.nanstd(v[tr])*np.isfinite(v[tr]).sum()**.5 for k,v in IC.items()}; top=sorted(t,key=lambda k:-abs(t[k]))[:n]
        S=np.where(U,np.nanmean([rk[k] if t[k]>0 else 1-rk[k] for k in top],0),np.nan); best=None
        for K in(10,20,40):
            for kp in(1,2,4):
                x=book(A,S,Rr,K,kp)[0]; z=x[tr&(x!=0)&np.isfinite(x)]; s=z.mean()/z.std()
                if best is None or s>best[0]: best=(s,K,kp,x)
        out[yr==Y]=best[3][yr==Y]
        if n==6 and Y in(c0,2012,2016,2020,2026): print('  ',Y,best[1:3],[(k,round(t[k],1)) for k in top])
    s=stat(out); print(f"{b} facts picked on earlier years only, top {n}: {s['cagr']:.1f} {s['sh']:.2f} {s['dd']:.1f}",years(out,A),flush=True)
