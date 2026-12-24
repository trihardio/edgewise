import duckdb,pandas as pd,night as N
from day import stat
y=N.lab(); a,b,s,l=N.book(y,3,parts=True); o=pd.read_parquet(N.L/'night.parquet',filters=[('adv','>=',5e7),('d','in',[pd.Timestamp(t) for t in ('2019-03-07','2026-01-26','2020-07-29')])])
c=duckdb.connect(); Y=N.H.parents[1]/'round19/us_factory/data/yh.parquet'
for t in ('2026-01-26','2020-07-29','2020-11-09','2024-02-13','2021-11-19','2019-03-07','2022-12-19'):
    T=pd.Timestamp(t); print(t,'long',[(r.sym,round(r.e*100,1),round(float(r.raw),2)) for r in l[l.d==T].itertuples()],'short',[(r.sym,round(r.e*100,1)) for r in s[s.d==T].itertuples()])
    k=o[o.d==T]
    if len(k): q=k[~(k.plow<=-.1)]; print('   lab file: long',[(r.sym,round(r.xg*100,1)) for r in k.nlargest(3,'gn').itertuples()],'short',[(r.sym,round(r.xg*100,1)) for r in q.nsmallest(3,'gn').itertuples()])
    m=pd.concat([l[l.d==T],s[s.d==T]]); m=m.loc[m.e.abs().idxmax()].sym; print('   ',m,[(str(d)[5:10],*[round(float(v),3) for v in r],vol) for d,*r,vol in c.sql(f"select d,o,h,l,c,v from '{Y}' where sym='{m}' and d between date '{t}'-interval 5 day and date '{t}'+interval 4 day order by d").fetchall()])
z=y[y.e.abs()<.6].copy(); z['s']=z.gn2; z=z[N.true_price(z)>=5]; N.run(z,'lab trees, 15:49, true price, nights over 60% left out as the lab does',save='night_1549_cap.csv')
