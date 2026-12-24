"""Crowd Clock rebuilt from the lab's description and the raw ProShares file, before reading the lab's clock code."""
import numpy as np, pandas as pd, itertools, sys
from pathlib import Path
H=Path(__file__).parent; R=H.parents[1]; L=H.parent/"etf_flows"
IDX={"SPX":dict(SSO=2,SH=-1,SDS=-2,UPRO=3,SPXU=-3),"NDX":dict(QLD=2,PSQ=-1,QID=-2,TQQQ=3,SQQQ=-3),"DJI":dict(DDM=2,DOG=-1,DXD=-2,UDOW=3,SDOW=-3),
 "RUT":dict(UWM=2,RWM=-1,TWM=-2,URTY=3,SRTY=-3),"MID":dict(MVV=2,MYY=-1,MZZ=-2,UMDD=3,SMDD=-3)}
SEC={"TEC":dict(ROM=2,REW=-2),"SEM":dict(USD=2,SSG=-2),"FIN":dict(UYG=2,SKF=-2,SEF=-1),"ENE":dict(DIG=2,DUG=-2),"MAT":dict(UYM=2,SMN=-2),"IND":dict(UXI=2,SIJ=-2),
 "DIS":dict(UCC=2,SCC=-2),"STA":dict(UGE=2,SZK=-2),"HLT":dict(RXL=2,RXD=-2),"UTL":dict(UPW=2,SDP=-2),"REA":dict(URE=2,SRS=-2,REK=-1),
 "EFA":dict(EFO=2,EFZ=-1,EFU=-2),"EEM":dict(EET=2,EUM=-1,EEV=-2),"JPN":dict(EZJ=2,EWV=-2),"CHN":dict(XPP=2,FXP=-2,YXI=-1),"BRA":dict(UBR=2,BZQ=-2)}
SIZES=[(1,1,0),(1,.5,0),(2,1,0),(1.5,1,.5),(2,1,.5),(3,1.5,0),(1,0,0),(2,0,0)]
def flows(path=L/"data/historical_nav.csv"):
    r=pd.read_csv(path,usecols=["Date","Ticker","NAV","Assets Under Management"]); r.columns=["d","s","nav","aum"]
    r["d"]=pd.to_datetime(r.d,format="mixed"); r=r[(r.nav>0)&(r.aum>0)].drop_duplicates(["d","s"])
    nav,aum=(r.pivot(index="d",columns="s",values=k).sort_index() for k in ("nav","aum"))
    f=aum-aum.shift(1)*nav/nav.shift(1)
    out={}
    fam=lambda F:{k:v for x in F.values() for k,v in x.items()}
    for g,F in dict(index=IDX,stock={**IDX,**SEC},ndx={"NDX":IDX["NDX"]},spx={"SPX":IDX["SPX"]}).items():
        w=pd.Series(fam(F)); w=w[w.index.isin(nav.columns)]; a=aum.shift(1)[w.index].where(f[w.index].notna())
        out[g]=(f[w.index]*w).sum(axis=1,min_count=1)/(a*w.abs()).sum(axis=1,min_count=1)
    return pd.DataFrame(out),nav
def market():
    y=pd.read_parquet(R/"round19/us_leverage/data/yahoo.parquet"); o={}
    for k in ("QQQ","SPY"): o[k]=y["Open"][k]*y["Adj Close"][k]/y["Close"][k]
    o=pd.DataFrame(o).dropna(); o.index=pd.to_datetime(o.index).astype("datetime64[ns]")
    return o
def bills(ix):
    f=pd.read_parquet(R/"round19/us_leverage/data/fred.parquet"); s=f[[c for c in f.columns if "TB3" in str(c) or "DGS3MO" in str(c)][0]].dropna()
    s.index=pd.to_datetime(s.index).astype("datetime64[ns]"); return (s.reindex(ix.union(s.index)).ffill().shift(1).reindex(ix)/100)
def score(flow,n,win=500,mn=120):
    # the file misses a few trading days; my first run (14.0% a year) went to cash for n days after each
    x=flow.rolling(n,min_periods=n//2).sum(); return (x-x.rolling(win,min_periods=mn).mean())/x.rolling(win,min_periods=mn).std()
def paths(fl,win=500,spans=(5,10,20,40),ks=(.25,.5,1),sizes=SIZES,mirror=False):
    P,N=[],[]
    for g,n,k in itertools.product(fl.columns,spans,ks):
        z=score(fl[g],n,win)
        if mirror: z=-z
        for s in sizes:
            e=pd.Series(np.select([z<-k,z>k],[s[0],s[2]],s[1]),z.index,dtype=float).where(z.notna())
            for sm in (1,5): P.append(e.rolling(sm).mean() if sm>1 else e); N.append((g,n,k,s,sm))
    return pd.concat(P,axis=1).to_numpy("float32"),N
def ret(pos,oo,rf,dt,c=5e-4,sp=.005):
    """pos[t]: held from open t to open t+1 (already shifted). oo aligned the same way."""
    p=np.nan_to_num(pos); tr=np.abs(np.diff(p,axis=0,prepend=0*p[:1]))
    b=rf*dt; b=b if p.ndim==1 else b[:,None]; q=oo if p.ndim==1 else oo[:,None]; d=dt if p.ndim==1 else dt[:,None]
    return p*q+(1-p)*b-np.maximum(p-1,0)*sp*d-c*tr
def stats(r,rf):
    r=pd.Series(r).dropna(); ex=r-rf.reindex(r.index); eq=(1+r).cumprod(); y=(r.index[-1]-r.index[0]).days/365.25
    return dict(cagr=100*(eq.iloc[-1]**(1/y)-1),sharpe=ex.mean()/ex.std()*252**.5,dd=100*(1-eq/eq.cummax().clip(lower=1)).max(),vol=r.std()*1587.45)
def ols(y,X,lag=10):
    A=np.c_[np.ones(len(X)),X]; b=np.linalg.lstsq(A,y,rcond=None)[0]; e=(y-A@b)[:,None]*A; S=e.T@e
    for l in range(1,lag+1): w=1-l/(lag+1); G=e[l:].T@e[:-l]; S+=w*(G+G.T)
    I=np.linalg.inv(A.T@A); V=I@S@I; return b*np.r_[25200,np.ones(X.shape[1])],b/np.sqrt(np.diag(V))
def setup(delay=0):
    fl,nav=flows(); o=market(); ix=o.index[(o.index>="2006-06-01")]; o=o.loc[ix]; oo=o.shift(-1)/o-1
    dt=pd.Series(ix,ix).diff().shift(-1).dt.days.fillna(1).to_numpy()/365.; rf=bills(ix)
    fl=fl.reindex(ix); return fl,oo,dt,rf,ix
def lagpos(P,delay=0):
    s=1+delay; Q=np.full_like(P,np.nan); Q[s:]=P[:-s]; return Q     # count of day D is held from the open of D+1
def roll(Vx,start,ix,top,first=2011,last=2026,begin="2008-01-01",weights=False):
    """Vx: excess returns [day,version]. Each January rank by Sharpe on days whose open-to-open return is complete before 1 January."""
    W=np.zeros(Vx.shape,"float32")
    for y in range(first,last+1):
        m=(ix>=begin)&(ix.year<y); m[np.flatnonzero(m)[-1]]=False
        s=Vx[m].mean(0)/Vx[m].std(0); pick=np.argsort(-np.nan_to_num(s,nan=-9))[:top]; W[np.ix_(ix.year==y,pick)]=1/top
    return W
# the claim says 768 versions and the best 76; its own formula and the lab's files hold 1,536, and the best tenth is 153
def build(fl,oo,dt,rf,ix,delay=0,c=5e-4,top=153,**kw):
    P,N=paths(fl,**kw); Q=np.nan_to_num(lagpos(P,delay)); V=[]
    for s in ("QQQ","SPY"): V.append(ret(Q,oo[s].fillna(0).to_numpy(),rf.to_numpy(),dt,c)-(rf.to_numpy()*dt)[:,None])
    V=np.concatenate(V,1).astype("float32"); W=roll(V,None,ix,top); n=Q.shape[1]
    q=(W[:,:n]*Q).sum(1); s=(W[:,n:]*Q).sum(1); return V,W,Q,q,s,N
def book(q,s,oo,dt,rf,c=5e-4):
    tot=q+s; b=rf.to_numpy()*dt; tr=np.abs(np.diff(q,prepend=0))+np.abs(np.diff(s,prepend=0))
    return q*oo.QQQ.fillna(0).to_numpy()+s*oo.SPY.fillna(0).to_numpy()+(1-tot)*b-np.maximum(tot-1,0)*.005*dt-c*tr
