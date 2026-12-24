"""The same question in the smaller companies with volume and the minute's HIGH (files data/ah, scores over .9, $50m-2bn, fresh, accepted in the evening): bought 5/15/30 minutes after acceptance, sold at the next opening / close / 5 / 20 sessions later."""
from us import *
v=pd.read_parquet(D/"ah_ev.parquet"); v=v[(v.book=="filing")&(v.when=="evening")]; out=[]; ms=sorted(p.stem for p in (D/"ah").glob("*.parquet"))
for m in ms:
    by=dict(tuple(pd.read_parquet(D/f"ah/{m}.parquet").sort_values(["ticker","t"]).groupby("ticker")))
    for r in v[v.m==m].itertuples():
        b=by.get(r.ys,by.get(r.ys.replace("-",".")))
        if b is None: continue
        q=b.t.values; p0=pd.Timestamp(r.prev); reg=b[(q>=np.datetime64(p0+pd.Timedelta(hours=15)))&(q<np.datetime64(p0+pd.Timedelta(hours=16)))]
        if not len(reg) or abs(reg.close.iloc[-1]/r.last-1)>.03: continue
        d=dict(j=r.j,i=r.i,score=r.score,mc=r.mc,hs=r.hs,last=r.last,over=r.over,day1=float(RX[r.i,r.j]))
        for dl in (5,15,30):
            n=b[(q>=np.datetime64((max(pd.Timestamp(r.et),p0+pd.Timedelta(hours=16))+pd.Timedelta(minutes=dl)).ceil("min")))&(q<np.datetime64(p0+pd.Timedelta(hours=20)))]; d[f"b{dl}"]=n.high.iloc[0]/r.last if len(n) else np.nan
            if len(n): h=n[n.t<n.t.iloc[0]+pd.Timedelta(minutes=30)]; d[f"v{dl}"]=(h.close*h.volume).sum()
        out.append(d)
t=pd.DataFrame(out).drop_duplicates(["j","i"]); t.to_parquet(D/"ah_eve.parquet"); print("months",len(ms),"events",len(t),"traded after 5 min",t.b5.notna().mean().round(2)); C=lambda a,b,h: np.exp(sum(np.log1p(np.nan_to_num(float(RX[a+x,b]))) for x in range(1,h+1) if a+x<T))
for zn,lo,hi in (("50-300",5e7,3e8),("300-2000",3e8,2e9)):
    for c in (.9,.95,.98):
        for hs_ in (.005,.015):
            q=t[(t.mc>=lo)&(t.mc<hi)&(t.score>c)&(t.hs<hs_)&t.b5.notna()]
            if len(q)<20: continue
            f=lambda x: (100*np.clip(x,-.5,.5)); d1=(1+q.day1)/q.b5-1; o1=(1+q.over)/q.b5-1; w=pd.Series(d1.values).groupby(q.i.values).mean(); u=q.b5>1.02; net=d1.clip(-.5,.5)-4*q.hs-.001; print(f"{zn:8s} >{c} spread<{hs_} n {len(q):3d}: evening price {f(q.b5-1).mean():+.2f} | to opening {f(o1).mean():+.2f} | to close {f(d1).mean():+.2f} med {f(d1).median():+.2f} up {100*(d1>0).mean():.0f}% t {w.mean()/w.std()*len(w)**.5:+.1f} net {100*net.mean():+.2f} | already 2% up: n {u.sum()} to close {f(d1[u]).mean():+.2f} net {100*net[u].mean():+.2f} | $ in 30 min, quarters {q.v5.quantile([.25,.5,.75]).round(-2).astype(int).tolist()}")
