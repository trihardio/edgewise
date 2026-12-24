"""Insider Scorecard on the repaired table: the lab's scores (round 19), twelve settings averaged, fills and costs as the reviewer corrected them.
prep -> data/ins.parquet; run -> data/ins_base.npz"""
import sys
from us import *
def prep():
    m=pd.read_pickle(RR/"round19/review_us_factory/data/cmp.pkl"); m=m[m.has&(m.ent>0)].copy()
    x=pd.DataFrame({"cik":m.cik.astype(int).values}); x["j"]=np.searchsorted(ciks.astype(int),x.cik) if (np.diff(ciks.astype(int))>0).all() else x.cik.map({int(c):n for n,c in enumerate(ciks)})
    d0=np.datetime64("2009-01-01"); import duckdb; cal=duckdb.sql(f"select distinct d from '{O19}/yh.parquet' where sym='SPY' and d>='2009-01-01' order by d").df().d.values.astype("datetime64[D]")
    x["i"]=np.searchsorted(days,cal[m.ent.astype(int).values]); 
    for c in ("q3","q5","q10","mc","dv20","hs","p","op","val","n","noff","nofc","stake","offer","r5","r21","r60","sd","dh"): x[c]=pd.to_numeric(m[c],errors="coerce").values
    x["src"]=m.src.values; x["tk"]=m.tk.values
    assert (ciks.astype(int)[x.j]==x.cik).all(); O=arr("O"); o=np.array([O[a,b] for a,b in zip(np.minimum(x.i,T-1),x.j)],"f8"); x["eo"]=np.where((x.op==1)&np.isfinite(o)&(o>.5)&(o<2),o,np.nan)
    ok=np.array([np.isfinite(RX[min(a,T-1),b]) for a,b in zip(x.i,x.j)]); print("events",len(x),"no real print on the buying day",(~ok).sum(),"of the picks over .90:",(~ok&(x.q5>=.9)).sum()); x["ok"]=ok
    half=np.select([(x.mc<1e8)|(x.dv20<5e5),(x.mc<3e8)|(x.dv20<2e6),(x.mc<1e9)|(x.dv20<1e7)],[.005,.0025,.001],.0003); g=pd.cut(x.mc,[0,1e8,3e8,1e9,np.inf],labels=False); med=x.groupby(g).hs.median(); x["cM"]=.0005+np.maximum(half,x.hs.fillna(g.map(med).astype(float))); x["cA"]=.0005+half; x.to_parquet(D/"ins.parquet"); return x
VI=[(h,p,n) for h in (3,5,10) for p in (.95,.90) for n in (5,10)]
def load(): x=pd.read_parquet(D/"ins.parquet"); return x,Book(x.j.values.astype(int),x.i.values,x.eo.values,x.cM.values,x.q5.values)
def book(x,B,keep=None,cost=1.,w=None,idle=TB,log=False):
    o=[]; v=[]; t=[]
    for h,p,n in VI:
        s=np.nan_to_num(x[f"q{h}"].values,nan=-1); k=np.flatnonzero((s>=p)&x.ok.values&(True if keep is None else keep)); q=B.run(k,h,n,w=w,cost=cost,start="2013-01-01",idle=idle,gap=10,score=s,log=log); o.append(q[0]); v.append(q[1]); t.append(q[2] if log else None)
    return (np.mean(o,0),np.mean(v,0),t) if log else (np.mean(o,0),np.mean(v,0))
if __name__=="__main__":
    if "prep" in sys.argv: prep()
    x,B=load(); r,v=book(x,B); show("Insider Scorecard, repaired table",r,"2013-01-01"); c=pd.read_csv(RR/"round19/review_us_factory/returns_insider_scorecard_corrected.csv"); s=pd.Series(c.iloc[:,1].values,pd.to_datetime(c.iloc[:,0])).reindex(pd.to_datetime(days)).fillna(0).values; show("review's corrected file",s,"2013-01-01"); m=yr>=2013; print("corr",np.corrcoef(r[m],s[m])[0,1]); r2,_=book(x,B,cost=2.); show("2x costs",r2,"2013-01-01"); np.savez(D/"ins_base.npz",r=r,v=v)
