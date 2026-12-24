"""Rebuild of "Thrown Out" from its description (written before opening the lab's code)."""
import numpy as np, pandas as pd
from pathlib import Path
D=Path(__file__).parent/"data"
MAP={"LMCA":"FWONA","LMCK":"FWONK","CTRP":"TCOM","WLTW":"WTW"}
OUT={"WBD","KHC","EA","AZN","ANSS","SPLK","SGEN","ATVI","FI","XLNX","MXIM","ALXN","CELG","CA","YHOO","NXPI","LLTC","SNDK","AVGO","ALTR","SIAL","DTV","CTRX","KRFT","DELL","LIFE","BMC","ORCL","PRGO","VMED","INFY","TEVA","CTXS"}  # taken over, merging or moved exchange
NO={("2013-01-15","LMCA")}   # swapped for its own spin-off
def px(tk):
    tk=MAP.get(tk,tk); f=D/"px"/f"{tk}.parquet"
    if not f.exists(): f=D/"px"/f"DB_{tk}.parquet"
    if not f.exists(): return None
    d=pd.read_parquet(f); a=d.adj_close/d.close; return pd.DataFrame({"o":d.open*a,"c":d.adj_close})
def events(december):
    t=pd.read_csv(D/"changes.csv",parse_dates=["date"]); t=t[(t.date>="2012-01-01")&t.rem.notna()]
    dec=(t.date.dt.month==12)&(t.date.dt.day>=15)
    x=t[~dec&~t.rem.isin(OUT)] if not december else t[dec|~t.rem.isin(OUT)]
    x=x[~x.apply(lambda r:(str(r.date.date()),r.rem) in NO,axis=1)]
    return x[["date","rem"]].sort_values("date").reset_index(drop=True)
Q=px("QQQ"); CAL=Q.index[(Q.index>="2011-12-01")&(Q.index<"2026-12-24")]
def evtest(x,Hs=(20,60,125,250)):
    rows=[]
    for r in x.itertuples():
        p=px(r.rem); i=CAL.searchsorted(r.date)
        if p is None or p.index[-1]<r.date or p.index[0]>r.date: rows.append(dict(date=r.date,tk=r.rem)); continue
        p=p.reindex(CAL); z=dict(date=CAL[i],tk=r.rem)
        for H in Hs:
            if i+H<len(CAL):
                e=p.o.iloc[i:i+H+1]; last=e.last_valid_index(); z[H]=(e[last]/e.iloc[0])/(Q.o[last]/Q.o[CAL[i]])-1; z[f"raw{H}"]=e[last]/e.iloc[0]-1
        rows.append(z)
    return pd.DataFrame(rows)
def book(x,H,cost=.0005,slots=5):
    """1/slots each (1/n when more are open), rest in QQQ; trades at the open, only on days a name comes or goes."""
    names={}; E={}; X={}
    for k,r in enumerate(x.itertuples()):
        p=px(r.rem)
        if p is None or p.index[-1]<r.date or p.index[0]>r.date: continue
        i=CAL.searchsorted(r.date); names[k]=p.reindex(CAL).ffill(); j=min(i+H,CAL.searchsorted(p.index[-1]))
        E.setdefault(i,[]).append(k); X.setdefault(j,[]).append(k)
    qo,qc=Q.o.reindex(CAL).values,Q.c.reindex(CAL).values; P={k:(v.o.values,v.c.values) for k,v in names.items()}
    hold={"Q":1.0}; out=np.zeros(len(CAL)); n=np.zeros(len(CAL),int)
    f=lambda k:(qo,qc) if k=="Q" else P[k]
    for i in range(1,len(CAL)):
        v0=sum(hold.values()); hold={k:v*f(k)[0][i]/f(k)[1][i-1] for k,v in hold.items()}
        if i in E or i in X:
            live=[k for k in hold if k!="Q" and k not in X.get(i,[])]+E.get(i,[]); w=1/max(slots,len(live)); V=sum(hold.values())
            new={k:w*V for k in live}; new["Q"]=V*(1-w*len(live)); c=cost*sum(abs(new.get(k,0)-hold.get(k,0)) for k in set(new)|set(hold))
            hold={k:v*(1-c/V) for k,v in new.items() if v>1e-12 or k=="Q"}
        hold={k:v*f(k)[1][i]/f(k)[0][i] for k,v in hold.items()}; out[i]=sum(hold.values())/v0-1; n[i]=len(hold)-1
    return pd.Series(out,CAL),pd.Series(n,CAL)
def stats(r):
    v=(1+r).cumprod(); y=(r.index[-1]-r.index[0]).days/365.25
    return dict(cagr=100*(v.iloc[-1]**(1/y)-1),sharpe=r.mean()/r.std()*252**.5,dd=100*(1-v/v.cummax()).max(),vol=100*r.std()*252**.5)
def t(a): a=np.asarray(a,float); a=a[~np.isnan(a)]; return a.mean()/a.std(ddof=1)*len(a)**.5,len(a)
if __name__=="__main__":
    q=Q.c.pct_change().reindex(CAL).fillna(0); q.iloc[0]=0
    for dec in (0,1):
        x=events(dec); e=evtest(x); e.to_csv(D/f"thrown_ev{dec}.csv",index=False)
        print("\n== december leavers",dec,"events",len(e),"no price:",list(e[e[20].isna()].tk) if len(e) else "")
        for H in (20,60,125,250):
            g=e.groupby("date")[H].mean(); a=e[H].dropna(); m=a.sort_values()
            print(H,"names",len(a),"mean %.1f median %.1f win %.0f"%(100*a.mean(),100*a.median(),100*(a>0).mean()),"| by date n=%d mean %.1f t=%.1f"%(g.count(),100*g.mean(),t(g)[0]),"| without best 3: %.1f"%(100*m[:-3].mean()))
    R={}
    for dec in (0,1):
        for H in (20,60,125,250):
            s,n=book(events(dec),H); R[(dec,H)]=s; d=s-q
            print("book",dec,H,{k:round(v,2) for k,v in stats(s["2012":]).items()},"diff ann %.1f t %.2f"%(d["2012":].mean()*25200,t(d["2012":])[0]),"avg open %.1f"%n["2012":].mean())
    R=pd.DataFrame(R); DF=R.sub(q,axis=0); ch=[]
    for y in range(2016,2027):
        p=DF["2012-01-01":f"{y-1}-12-31"]; k=(p.mean()/p.std()).idxmax(); ch.append(R[k][str(y)]); print(y,k,"%.1f / QQQ %.1f"%(100*((1+R[k][str(y)]).prod()-1),100*((1+q[str(y)]).prod()-1)))
    c=pd.concat(ch); d=c-q[c.index]; print("ROLLING",stats(c),"\nQQQ",stats(q[c.index]),"\ndiff ann %.2f t %.2f"%(d.mean()*25200,t(d)[0]))
    m=R.mean(axis=1)["2016":]; d=m-q["2016":]; print("mean of 8",stats(m),"t %.2f"%t(d)[0]); m=R[[(0,h) for h in (20,60,125,250)]].mean(axis=1)["2016":]; d=m-q["2016":]; print("mean of 4 no-dec",stats(m),"t %.2f"%t(d)[0])
    c.rename("ret").rename_axis("date").to_csv(D/"thrown_rebuild.csv"); R.to_pickle(D/"thrown_R.pkl")
