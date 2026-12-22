"""VIX futures from Cboe files: S&P-style constant 30-day short-term return (same roll as VXX/SVXY), front spreads, check against VXX and SVXY."""
from lib import *
def load():
    o=[]
    for f in sorted((HERE/"data/vx").glob("*.csv")):
        L=f.read_text(errors="replace").splitlines(); i=next(k for k,l in enumerate(L) if l.startswith("Trade Date"))
        rows=[l.split(",")[:11] for l in L[i+1:] if l[:1].isdigit()]
        d=pd.DataFrame(rows).iloc[:,[0,2,5,6]]; d.columns=["d","open","close","settle"]; d["d"]=pd.to_datetime(d["d"],format="mixed")
        for c in("open","close","settle"): d[c]=pd.to_numeric(d[c],errors="coerce")
        d=d[d.settle>0].drop_duplicates("d").set_index("d")
        if len(d)<5: continue
        # before 26 Mar 2007 prices were quoted times ten
        k=d.index<pd.Timestamp("2007-03-26"); d.loc[k]=d.loc[k].where(d.loc[k]<100,d.loc[k]/10) if f.name.startswith("old") else d.loc[k]
        if f.name.startswith("new"): exp=pd.Timestamp(f.stem[4:])
        else:
            p=pd.Period(f.stem[4:].replace("_","-"),"M"); n=(p+1).to_timestamp(); fri=n+pd.Timedelta(days=(4-n.weekday())%7+14); exp=fri-pd.Timedelta(days=30)
        d["exp"]=exp; o.append(d.reset_index())
    x=pd.concat(o); x=x[x.d<=x.exp]; return x.drop_duplicates(["d","exp"]).sort_values(["d","exp"])
def index():
    x=load(); S=x.pivot(index="d",columns="exp",values="settle"); O=x.pivot(index="d",columns="exp",values="open").where(lambda z:z>0)
    S=S.loc["2006-01-01":]; days=S.index; ex=list(S.columns); out=[]
    prev=None
    for i in range(1,len(days)):
        t,p=days[i],days[i-1]
        # weights set at the close of p; m1 = first contract that expires after p's next settlement period
        cur=[e for e in ex if e>p]; m1,m2=cur[0],cur[1]
        last=[e for e in ex if e<=p]; start=last[-1] if last else days[0]
        dt=((days>=start)&(days<m1)).sum() if m1<=days[-1] else np.busday_count(start.date(),m1.date()); dr=((days>p)&(days<m1)).sum() if m1<=days[-1] else np.busday_count(p.date(),m1.date())-1
        w=dr/max(dt,1); a0,b0=S.at[p,m1],S.at[p,m2]
        a1=S.at[t,m1] if not np.isnan(S.at[t,m1]) else np.nan; b1=S.at[t,m2]
        if np.isnan(a1): a1=P["VIX"].get(t,np.nan)
        ret=(w*a1+(1-w)*b1)/(w*a0+(1-w)*b0)-1
        oa,ob=O.at[t,m1] if m1 in O and t in O.index else np.nan,O.at[t,m2]
        on=(w*oa+(1-w)*ob)/(w*a0+(1-w)*b0)-1
        out.append((t,ret,on,a0,b0))
    z=pd.DataFrame(out,columns=["d","vx","vx_on","f1","f2"]).set_index("d"); return z
if __name__=="__main__":
    z=index(); z.to_parquet(HERE/"data/vxst.parquet"); print(z.shape,z.isna().sum().to_dict(),z.index[0],z.index[-1])
    print(z.vx.nlargest(4).round(3).to_dict()); print(z.vx.nsmallest(3).round(3).to_dict())
    for e,k in(("VXX",1),("VIXY",1),("SVXY",-1)):
        a=A[e].dropna().pct_change().dropna(); d=pd.concat([a,k*z.vx],axis=1).dropna()
        for q in((None,"2018-02-04"),("2018-03-01",None)):
            w=d.loc[q[0]:q[1]]
            if len(w)>50: print(e,q,len(w),"corr",round(w.corr().iloc[0,1],4),"beta",round(np.polyfit(w.iloc[:,1],w.iloc[:,0],1)[0],3),"diff%/yr",round((w.iloc[:,0]-w.iloc[:,1]).mean()*25200,1))
