"""Can the night's move be bought? For each sampled event: the first traded minute after acceptance plus a delay, against the last regular price and against the next open where the books buy today."""
from us import *
v=pd.read_parquet(D/"ah_ev.parquet"); have=[p.stem for p in sorted((D/"ah").glob("*.parquet"))]; v=v[v.m.isin(have)].reset_index(drop=True); out=[]
for m in have:
    x=pd.read_parquet(D/f"ah/{m}.parquet"); x=x.sort_values(["ticker","t"]); by=dict(tuple(x.groupby("ticker")))
    for r in v[v.m==m].itertuples():
        b=None
        for s in dict.fromkeys(filter(None,(r.ys,r.tk if isinstance(r.tk,str) else None))):
            b=by.get(s,by.get(s.replace("-",".")))
            if b is not None: break
        o=dict(book=r.book,when=r.when,score=r.score,mc=r.mc,over=r.over,m=m,hs=r.hs,last=r.last,day=r.day,j=r.j,i=r.i,s=s,found=b is not None)
        if b is not None:
            pv,dy=pd.Timestamp(r.prev),pd.Timestamp(r.day); reg=b[(b.t>=pv+pd.Timedelta(hours=15))&(b.t<pv+pd.Timedelta(hours=16))]; o["ref"]=reg.close.iloc[-1] if len(reg) else np.nan; e=pd.Timestamp(r.et); op=b[(b.t>=dy+pd.Timedelta(hours=9.5))&(b.t<dy+pd.Timedelta(hours=9.75))]; o["open1"]=op.close.iloc[0] if len(op) else np.nan
            night=b[((b.t>=pv+pd.Timedelta(hours=16))&(b.t<pv+pd.Timedelta(hours=20)))|((b.t>=dy+pd.Timedelta(hours=4))&(b.t<dy+pd.Timedelta(hours=9.45)))]; pre=night[(night.t<e.floor("min"))]; o["pre_n"]=len(pre); o["pre_last"]=pre.close.iloc[-1] if len(pre) else o["ref"]
            for dl_ in (1,5,15,30,60):
                a=night[night.t>=(e+pd.Timedelta(minutes=dl_)).ceil("min")]; ev=a[a.t<pv+pd.Timedelta(hours=20)] if r.when=="evening" else a
                for tag,q in (("e",ev),("n",a)):
                    if len(q): f=q.iloc[0]; w=q[q.t<=f.t+pd.Timedelta(minutes=30)]; o[f"{tag}{dl_}_h"],o[f"{tag}{dl_}_v"],o[f"{tag}{dl_}_t"]=f.high,(w.close*w.volume).sum(),(f.t-e).total_seconds()/60; o[f"{tag}{dl_}_w"]=(w.high*w.volume).sum()/max(w.volume.sum(),1)
        out.append(o)
t=pd.DataFrame(out); t.to_parquet(D/"ah_t.parquet"); print("months",have,"events",len(t),"ticker found",t.found.mean().round(3),"price of the last regular minute within 1% of our close",(np.abs(t.ref/t["last"]-1)<.01).mean().round(3))
t["o"]=t["last"]*(1+t.over)/t["last"]           # next open over last close
g=t[(np.abs(t.ref/t["last"]-1)<.03)]
def cell(q,p): 
    q=q[np.isfinite(q[p])]; f=q[p]/q["last"]-1; gain=q.o/(q[p]/q["last"])-1; return f"{len(q)} filled at {100*f.mean():+.1f}, open {100*(q.o-1).mean():+.1f}, saved {100*gain.mean():+.2f} (median {100*gain.median():+.2f}, t {gain.mean()/gain.std()*len(q)**.5:+.1f})"
for bk,cs in (("insider",(.9,.95)),("filing",(.9,.97,.98))):
    for wh in ("evening","morning"):
        for c in cs:
            q=g[(g.book==bk)&(g.when==wh)&(g.score>c)]
            if len(q)<8: continue
            print(f"\n{bk} {wh} >{c}: {len(q)} events, night move {100*q.over.mean():+.2f}; traded after hours within the evening, 5 min after acceptance: {np.isfinite(q.get('e5_h',pd.Series(np.nan,q.index))).mean()*100:.0f}%")
            for p in ("e1_h","e5_h","e15_h","e30_h","e60_h","e5_w","n5_h"):
                if p in q and np.isfinite(q[p]).sum()>5: print("  ",p,cell(q,p),"dollars in the next 30 min, median",int(q[p[:-1]+"v"].median()) if p[:-1]+"v" in q else "")
