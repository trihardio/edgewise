"""Is the opening price of our daily table a price that could be had? Every event with minute bars, evening and morning ones: price of the table's open against the minute bars of the buying morning.
The table's gain from the open is compared with buying at the end of the first minute, 5, 15, 30, 60 minutes later, and at the average price of the first 15 minutes. -> data/open_fill.parquet"""
from us import *
v=pd.read_parquet(D/"ah_ev.parquet"); have=[p.stem for p in sorted((D/"ah").glob("*.parquet"))]; v=v[v.m.isin(have)]; out=[]
for m in have:
    x=pd.read_parquet(D/f"ah/{m}.parquet").sort_values(["ticker","t"]); by=dict(tuple(x.groupby("ticker")))
    for r in v[v.m==m].itertuples():
        b=None
        for s in dict.fromkeys(filter(None,(r.ys,r.tk if isinstance(r.tk,str) else None))):
            b=by.get(s,by.get(s.replace("-",".")))
            if b is not None: break
        if b is None: continue
        dy=pd.Timestamp(r.day); d=b[(b.t>=dy+pd.Timedelta(hours=9.5))&(b.t<=dy+pd.Timedelta(hours=10.5))]
        if not len(d): continue
        o=dict(book=r.book,when=r.when,score=r.score,mc=r.mc,hs=r.hs,m=m,j=r.j,i=r.i,op=r.last*(1+r.over),first=(d.t.iloc[0]-dy).total_seconds()/60-570,v1=(d.close*d.volume)[d.t<dy+pd.Timedelta(minutes=571)].sum(),v15=(d.close*d.volume)[d.t<dy+pd.Timedelta(minutes=585)].sum())
        for n in (1,5,15,30,60):                      # last trade before 9:30 + n minutes, only when something had traded by then
            q=d[d.t<dy+pd.Timedelta(minutes=570+n)]; o[f"c{n}"]=q.close.iloc[-1] if len(q) else np.nan
        q=d[d.t<dy+pd.Timedelta(minutes=585)]; o["vw"]=(q.close*q.volume).sum()/max(q.volume.sum(),1) if len(q) else np.nan; q=d[d.t<dy+pd.Timedelta(minutes=575)]; o["hi5"]=q.high.max() if len(q) else np.nan; out.append(o)
t=pd.DataFrame(out); t.to_parquet(D/"open_fill.parquet"); print("months",len(have),"events",len(t),"traded in the first minute",(t["first"]==0).mean().round(2),"dollars in the first minute, median",int(t.v1.median()),"in 15 minutes",int(t.v15.median()))
def line(tag,q):
    o=f"{tag:34s} n {len(q):4d} |"
    for c in ("c1","c5","c15","c30","c60","vw","hi5"):
        z=q[c]/q.op-1; z=z[np.isfinite(z)&(z.abs()<.5)]; o+=f" {c} {1e4*z.mean():+5.0f} ({z.mean()/z.std()*len(z)**.5:+.1f}, med {1e4*z.median():+.0f})"
    print(o)
for bk,cs in (("filing",(.9,.97,.98)),("insider",(.9,.95))):
    for c in cs:
        for w in ("evening","morning"): q=t[(t.book==bk)&(t.score>c)&(t.when==w)]; line(f"{bk} {w} >{c}",q) if len(q)>9 else None
q=t[t.score>.95]; print("cost above the table's open in bps, by year:",{y:(round(1e4*(g.c5/g.op-1).clip(-.5,.5).mean()),len(g)) for y,g in q.groupby(q.m.str[:4])}); print("by half-spread third:",(1e4*(q.c5/q.op-1).clip(-.5,.5)).groupby(pd.qcut(q.hs,3)).mean().round(0).tolist(),"mean half-spread bps",(1e4*q.hs).groupby(pd.qcut(q.hs,3)).mean().round(0).tolist())
