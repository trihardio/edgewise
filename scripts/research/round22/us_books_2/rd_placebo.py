"""Report Day: the same names one, two and five sessions before and after (opening to close), and dollars that trade in the evening by size."""
from us import *
t=pd.read_parquet(D/"rd_min.parquet").drop_duplicates("a"); t=t[t.pre&(t.hs<.005)&(t.mc>=5e8)&(t.z>.95)&(yr[t.i.values]>=2014)]; import fd; L,_=fd.load(); jj=L["j"].astype(int)[t.a.values]; ii=t.i.values; O=arr("O")
for h in (-5,-2,-1,0,1,2,5):
    u=ii+h; ok=(u<T)&(u>0); o=np.array([O[a,b] if k else np.nan for a,b,k in zip(np.clip(u,0,T-1),jj,ok)],"f8"); x=1/o-1; x=np.where((o>.5)&(o<2),x,np.nan); f=np.isfinite(x); d=pd.Series(x[f]).groupby(u[f]).mean(); print(f"session {h:+d}: n {f.sum()} opening to close {100*x[f].mean():+.2f}% median {100*np.median(x[f]):+.2f} up {100*(x[f]>0).mean():.0f}% t {d.mean()/d.std()*len(d)**.5:+.1f}")
e=pd.read_parquet(D/"ah_eve.parquet")
for lo,hi in ((5e7,3e8),(3e8,1e9),(1e9,2e9)): q=e[(e.mc>=lo)&(e.mc<hi)&(e.score>.9)]; v=q.v15[q.b15.notna()]; print(f"${lo/1e6:.0f}-{hi/1e6:.0f}m: evening trade 15+ minutes after acceptance {q.b15.notna().mean():.2f} of {len(q)}; dollars in the next 30 minutes, quarters {v.quantile([.25,.5,.75]).round(-2).astype(int).tolist()}")
