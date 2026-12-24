"""Insider Scorecard with a faster fill: purchases reported before 15:00 New York are bought at that day's close instead of the next open. Also: which part of the day the picks earn, and the spread as a filter."""
from us import *
import ins
def prep():
    m=pd.read_pickle(RR/"round19/review_us_factory/data/cmp.pkl"); m=m[m.has&(m.ent>0)]; pd.DataFrame({"hr":m.hr.values,"lagd":m.lagd.values,"d":m.d.values}).to_parquet(D/"ins_hr.parquet")
if __name__=="__main__":
    prep(); x,B=ins.load(); h=pd.read_parquet(D/"ins_hr.parquet"); i=x.i.values.astype(int); j=x.j.values.astype(int); d=h.d.values.astype("datetime64[D]"); same=(days[np.minimum(i-1,T-1)]==d); y=yr[np.minimum(i,T-1)]; top=x.ok.values&(np.nan_to_num(x.q5.values,nan=-1)>=.9)&(y>=2013)
    O=arr("O"); eo=x.eo.values; r=np.array([RX[min(a,T-1),b] for a,b in zip(i,j)],"f8"); ov=(1+r)*eo-1                       # last close to the open: day return x open/close
    prev=np.array([np.isfinite(RX[a-1,b]) for a,b in zip(i,j)]); print("filed on the session before the entry",same[top].mean().round(2),"hours",pd.Series(h.hr.values[top]).value_counts().sort_index().to_dict())
    for nm,k in (("accepted before 15:00",h.hr.values<15),("15:00-15:59",h.hr.values==15),("16:00 and later",h.hr.values>=16)):
        q=top&k&same&np.isfinite(ov)&prev; print(f"{nm}: {q.sum()} picks, last close to next open {100*ov[q].mean():+.2f}% (t {ov[q].mean()/ov[q].std()*q.sum()**.5:+.1f}, median {100*np.median(ov[q]):+.2f})")
    early=(h.hr.values<15)&same&prev; b,_=ins.book(x,B); show("base",b,"2013-01-01"); rows=[]
    x2=x.copy(); x2.loc[early,"i"]=i[early]-1; x2.loc[early,"eo"]=np.nan; B2=Book(j,x2.i.values,x2.eo.values,x2.cM.values,x2.q5.values); r2,_=ins.book(x2,B2); s=show("reported before 15:00: bought at that close",r2,"2013-01-01"); print("     ",dl(r2,b,"2013-01-01")); rows.append(["insider fill","same close before 15:00",s["cagr"],s["sh"],""])
    for nm,kp in {"only those reported before 15:00":h.hr.values<15,"only later ones":h.hr.values>=15,"half-spread under 1%":x.cM.values<.0105,"half-spread under 0.6%":x.cM.values<.0065,"market value $300m+":x.mc.values>=3e8}.items(): q,_=ins.book(x2,B2,kp); s=show("  "+nm,q,"2013-01-01"); print("     ",dl(q,b,"2013-01-01")); rows.append(["insider filter",nm,s["cagr"],s["sh"],""])
    np.savez(D/"ins_fast.npz",r=r2,b=b); trial(rows)
