"""Reviewer's rebuild from the description. Written before the lab's code was opened."""
import numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
from pathlib import Path
H=Path(__file__).parent; D=H/"data"; R20=H.parents[1]/"round20/review_macro_new/data"; ANN=np.sqrt(252)
MK=["CORN","SOYBEAN","SOYMEAL","SOYOIL","WHEAT","REDWHEAT"]            # WHEAT = Chicago soft red, REDWHEAT = Kansas hard red
CROP={"corn":["CORN"],"soy":["SOYBEAN","SOYMEAL","SOYOIL"],"srw":["WHEAT"],"hrw":["REDWHEAT"]}
def fut():
    r=pd.read_parquet(R20/"fut.parquet")[MK]; r.index=r.index.astype("datetime64[ns]"); m=pd.read_csv(R20/"meta.csv").set_index("i").loc[MK]
    return r["1989-06":],m
def insp():
    d=pd.read_parquet(D/"insp.parquet"); d["mt"]=pd.to_numeric(d["mt"]); d["date"]=d.date.astype("datetime64[ns]"); k=d["class"].fillna("").str.upper()
    c=np.select([d.grain.eq("CORN"),d.grain.str.startswith("SOYB"),d.grain.eq("WHEAT")&k.eq("SRW"),d.grain.eq("WHEAT")&k.eq("HRW")],["corn","soy","srw","hrw"],"")
    d["c"]=c; d["cn"]=d.destination.fillna("").str.upper().str.contains("CHINA")&~d.destination.fillna("").str.upper().str.contains("TAIWAN"); d=d[d.c!=""]
    wk=pd.date_range(d.date.min(),d.date.max(),freq="7D")
    f=lambda x: x.pivot_table(index="date",columns="c",values="mt",aggfunc="sum").reindex(wk).fillna(0)[["corn","soy","srw","hrw"]]
    return f(d),f(d[d.cn]),f(d[~d.cn])
def esr():
    d=pd.read_parquet(D/"esr.parquet"); d["date"]=d.date.astype("datetime64[ns]"); n=d.commodity.str.lower()
    d["c"]=np.select([n.eq("corn"),n.str.startswith("soybean"),n.eq("wheat")],["corn","soy","srw"],"")   # the table has one wheat row, so both wheats share it
    d=pd.concat([d[d.c!=""],d[d.c.eq("srw")].assign(c="hrw")]); g=d.groupby(["date","c"])[["wkexportscmy","netsalescmy","netsalesnmy","outsalescmy","outsalesnmy"]].sum().unstack()
    g=g.reindex(pd.date_range(g.index.min(),g.index.max(),freq="7D"))
    cols=["corn","soy","srw","hrw"]; ex=g.wkexportscmy[cols]; net=(g.netsalescmy+g.netsalesnmy)[cols]; out=(g.outsalescmy+g.outsalesnmy)[cols]
    return ex,net,out
def seas(x):                                                             # mean of the same week +-2 in the five years before
    p=[x.shift(52*k+j) for k in range(1,6) for j in range(-2,3)]
    s=sum(q.fillna(0) for q in p); n=sum(q.notna().astype(int) for q in p); return (s/n).where(n>=15)
def rel_sales(w):                                                        # when a week's sales report could be read
    w=pd.DatetimeIndex(w); r=pd.Series(w+pd.Timedelta(days=8),index=w)
    for a,b,t in [("2013-09-26","2013-10-17","2013-11-01"),("2018-12-20","2019-02-14","2019-02-25"),("2025-09-25","2025-11-13","2026-01-06"),("2025-11-20","2025-12-25","2026-01-16")]:
        m=(w>=a)&(w<=b); r[m]=np.maximum(r[m].values,np.datetime64(t))
    return r
def daily(x,rel,days,norm=750):
    """Weekly deviation (already in weeks of exports) to a daily signal: over its own trailing 750-day mean size, +-2."""
    y=x.copy(); y.index=pd.DatetimeIndex(rel); y=y[~y.index.duplicated(keep="last")].sort_index()
    y=y.reindex(days.union(y.index)).ffill(limit=30).reindex(days)
    return (y/y.abs().rolling(norm,min_periods=250).mean()).clip(-2,2)
def dev(x,n,scale,level=False):
    a=x if level else x.rolling(n,min_periods=max(1,int(n*.8))).sum()
    return (a-seas(a)).div(scale)
def versions(lag_insp=12,sales_extra=0,dayset=None):
    I,C,N=insp(); ex,net,out=esr(); V={}
    si=I.rolling(260,min_periods=100).mean(); se=ex.rolling(260,min_periods=52).mean()
    ri=I.index+pd.Timedelta(days=lag_insp); rs=rel_sales(ex.index)+pd.Timedelta(days=sales_extra)
    for n in (4,13,26,52):
        V[f"insp{n}"]=daily(dev(I,n,si),ri,dayset); V[f"inspCN{n}"]=daily(dev(C,n,si),ri,dayset); V[f"inspXC{n}"]=daily(dev(N,n,si),ri,dayset)
        V[f"net{n}"]=daily(dev(net,n,se),rs,dayset); V[f"ship{n}"]=daily(dev(ex,n,se),rs,dayset)
    V["out"]=daily(dev(out,1,se,True),rs,dayset)
    mean=lambda ks: sum(V[k].fillna(0) for k in ks)/sum(V[k].notna().astype(int) for k in ks).replace(0,np.nan)
    V["inspB"]=mean([f"insp{n}" for n in (4,13,26,52)]); V["salesB"]=mean([f"{a}{n}" for a in ("net","ship") for n in (13,26,52)]+["out"]); V["allB"]=mean(["inspB","salesB"])
    return V
class Fut:
    def __init__(s):
        s.r,s.m=fut(); s.days=s.r.index; s.live=s.r.notna()&(s.r.abs().rolling(20,min_periods=1).sum()>0)
        s.vol=s.r.ewm(span=60,min_periods=40).std()*ANN
        y=s.days.year; mult=np.where(y<2000,3.,np.where(y<2010,2.,1.))
        s.c=pd.DataFrame(np.outer(mult,s.m.costbp.values/1e4),s.days,MK); s.roll=pd.DataFrame(np.outer(mult,2*s.m.ryr*s.m.costbp/1e4/252),s.days,MK)
    def spread(s,v): return pd.DataFrame({m:v[c] for c,ms in CROP.items() for m in ms})[MK]
    def weight(s,v,risk=.10):
        f=s.spread(v) if "corn" in v else v; f=f.where(s.live); n=f.notna().sum(axis=1).replace(0,np.nan)
        return (f*risk/s.vol).div(np.sqrt(n),axis=0).fillna(0)
    def pnl(s,w,k=1.,lag=2):                                              # known close t, filled close t+1, first return t+2
        h=w.shift(lag).fillna(0); tr=h.diff().abs().fillna(0)
        return (h*s.r.fillna(0)).sum(axis=1)-k*(tr*s.c+h.abs()*s.roll).sum(axis=1)
def lever(w,pnl_fn,target=.10,n=60,cap=1.,gross=lambda w:w.abs().sum(axis=1)):
    """Scale to target from the last 60 days of the book as held; cut gross to cap."""
    y=pnl_fn(w,0.); v=y.rolling(n,min_periods=40).std()*ANN; q=(target/v).replace(np.inf,np.nan).fillna(0).clip(upper=20)
    w=w.mul(q,axis=0); g=gross(w); return w.mul((cap/g).clip(upper=1).replace(np.inf,1).fillna(0),axis=0)
def rolling(W,P2,first,minyrs=4,share=1/3):
    """Each January keep the best share by Sharpe at 2x costs on everything to 28 December; average their weights."""
    days=P2.index; yrs=sorted(set(days.year)); keys=list(W); out=[]; pick={}
    A={k:P2[k].ne(0).idxmax() for k in keys}
    for y in yrs:
        if y<first: continue
        past=P2[:f"{y-1}-12-28"]; ok=[k for k in keys if (past.index[-1]-A[k]).days>=minyrs*365.25-30]
        if not ok: continue
        sh=pd.Series({k:past.loc[A[k]:,k].mean()/past.loc[A[k]:,k].std() for k in ok}); top=sh.nlargest(max(1,int(np.ceil(len(ok)*share)))).index
        pick[y]=list(top); d=days[days.year==y]; out.append(sum(W[k].loc[d] for k in top)/len(top))
    return pd.concat(out),pick
def st(y,name=""):
    y=y.dropna(); e=(1+y).cumprod(); dd=float((1-e/e.cummax()).max()); n=len(y)/252; yr=y.groupby(y.index.year).apply(lambda x:(1+x).prod()-1); b=y[y.index.year!=yr.idxmax()]
    wk=y.resample("W").sum(); s=lambda x: x.mean()/x.std()*ANN if len(x)>60 else np.nan
    return dict(name=name,cagr=round(100*(e.iloc[-1]**(1/n)-1),2),sr=round(s(y),2),dd=round(100*dd,1),vol=round(100*y.std()*ANN,1),nobest=round(s(b),2),to09=round(s(y[:"2009"]),2),s10_17=round(s(y["2010":"2017"]),2),s18=round(s(y["2018":]),2),s23=round(s(y["2023":]),2),wkwin=round(100*(wk>0).mean())),yr
