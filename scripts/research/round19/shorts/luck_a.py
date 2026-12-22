"""Luck check for the listing short: same number of entries a year on random coin-days, same stop, exits, hedge and sizing."""
from final_a import *
x,T=chain(); n=T.groupby(T.t.dt.year).size(); rng=np.random.default_rng(7); yr=pd.to_datetime(t.day,unit="D").dt.year.to_numpy()
for nm,(a,b) in {"age 90-390 (not new)":(90,390),"age 3-45 (new, any day)":(3,45)}.items():
    out=[]
    pool=(t.age>=a)&(t.age<=b)&(t.lead<=5000)
    for s in range(15):
        m=np.zeros(len(t),bool)
        for Y in range(2022,2027):
            i=np.flatnonzero(pool.to_numpy()&(yr==Y)); m[rng.choice(i,int(n[Y]*1.12),replace=False)]=True
        m=pd.Series(m,t.index); T1,M1=run(D,*frames(t,m,t.hh5.clip(upper=.6))); y=book(T1,M1,.01,.1,1.,H.mix,1.5,start="2022-01-01",end=END); s_=stat(y,"2022-01-01"); out.append((len(T1),T1.R.mean(),s_["cagr"],s_["sr"]))
    o=np.array(out); print(nm,"n %.0f R %.3f (max %.3f) cagr %.1f (max %.1f) sr %.2f (max %.2f)"%(o[:,0].mean(),o[:,1].mean(),o[:,1].max(),o[:,2].mean(),o[:,2].max(),o[:,3].mean(),o[:,3].max()))
