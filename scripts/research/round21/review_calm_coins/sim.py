"""Reviewer's own simulator, written from the rule text before reading the lab's code."""
import numpy as np,pandas as pd,csv,itertools,functools
from r17 import r17
R="scripts/research/round21/review_calm_coins/data/"
MAJ={"BTCUSDT","ETHUSDT","SOLUSDT","BNBUSDT","XRPUSDT"}
MEME2={"1000WHYUSDT","NEIROETHUSDT","SLERFUSDT","TOSHIUSDT"}
def load(uni="lab"):
    P={}
    for k in("open","high","low","close","qv","fund"):  # own hourly build to 31 October 2026; round 17 daily tables fill November and coins without hourly files
        a=pd.read_parquet(R+k+".parquet"); a=a[a.index<"2026-11-01"]
        q=r17("fund_pnl" if k=="fund" else k)
        P[k]=a.combine_first(q)
    c={r["symbol"]:r for r in csv.DictReader(open("scripts/research/round20/statarb/data/coins.csv")) if r["exchange"]=="binance"}
    x=pd.read_parquet("data/cache/miner_all/days.parquet"); x["day"]=pd.to_datetime(x.day,utc=True); last=P["close"].index.max()
    fx=pd.read_parquet("data/cache/miner_all/funding.parquet"); fx.index=pd.to_datetime(fx.index,utc=True)
    end=pd.Timestamp("2026-12-22",tz="UTC"); cols=[s for s in P["close"].columns if s in c or uni=="all"]
    new=sorted(set(x.sym)-set(P["close"].columns)); P["_new"]=new
    # shortcut: coins listed after Oct 2026 are left out; none can reach 60 days before the last open entry (11 Nov 2026)
    idx=pd.date_range(pd.Timestamp("2020-01-01",tz="UTC"),end); out={}
    for k in("open","high","low","close","qv"):
        e=x[(x.day>last)&(x.day<=end)].pivot(index="day",columns="sym",values=k)
        out[k]=pd.concat([P[k][cols],e.reindex(columns=cols)]).reindex(idx).astype("float64")
    f=P["fund"].reindex(columns=cols); out["fund"]=pd.concat([f[f.index<=last],fx[(fx.index>last)&(fx.index<=end)].reindex(columns=cols)]).reindex(idx).astype("float64")
    cost=np.array([.0005+(.0002 if s in MAJ else (float(c[s]["slip"]) if s in c else .01 if s in MEME2 else .001)) for s in cols])
    return idx,cols,out,cost
class M:
    def __init__(s,uni="lab",start="2020-07-01"):
        s.idx,s.cols,D,s.cost=load(uni); s.D=D
        s.O=D["open"].values; s.H=D["high"].values; s.C=D["close"].values; s.F=np.nan_to_num(D["fund"].values)
        C=D["close"]; s.Cf=C.ffill().values
        lr=np.log(C/C.shift(1)); s.vol={w:lr.rolling(w,min_periods=int(np.ceil(.8*w))).std().shift(1).values for w in(30,90,180)}
        s.liq=D["qv"].rolling(30,min_periods=20).median().shift(1).values
        s.age=(C.notna().cumsum()).shift(1).values
        s.alive=C.shift(1).notna().values & D["open"].notna().values
        b=C["BTCUSDT"]; s.bull=(b>b.rolling(200).mean()).shift(1,fill_value=False).values; s.bullok=b.rolling(200).mean().shift(1).notna().values
        s.lastbar=np.array([np.flatnonzero(~np.isnan(s.C[:,j])).max() if (~np.isnan(s.C[:,j])).any() else -1 for j in range(len(s.cols))])
        ma=C.rolling(50,min_periods=40).mean(); s.ab=((C>ma).where(ma.notna()&C.notna())).shift(1).astype(float).values
        s.t0=s.idx.get_loc(pd.Timestamp(start,tz="UTC"))
        s.U={u:[s.univ(i,u) for i in range(len(s.idx))] for u in(100,200)}
    def univ(s,i,n):
        ok=np.flatnonzero(s.alive[i]&(s.liq[i]>=2e6)&(s.age[i]>=60)); return ok[np.argsort(-s.liq[i][ok],kind="stable")][:n]
    def gate(s,i,u,g):
        if g=="always":return True
        if g=="bull":return bool(s.bull[i])
        if g=="bear":return bool(s.bullok[i] and not s.bull[i])
        a=np.nanmean(s.ab[i][s.U[u][i]]) if len(s.U[u][i]) else np.nan
        return a>.6 if g=="broad" else a<.4
    def picks(s,i,w,u,sw,lw=.2):
        U=s.U[u][i]; v=s.vol[w][i][U]; U=U[~np.isnan(v)]; v=v[~np.isnan(v)]; m=len(U)
        if m<10:return U[:0],U[:0]
        o=U[np.argsort(v,kind="stable")]; return o[:int(round(m*lw))],o[m-int(round(m*sw)):]
    def sub(s,w,u,sw,stop,g,first,cm=1.0,sl=.005,pick=None,rate=1.0,side=0):
        """equity path of one sub-account; first = its first renewal index"""
        T=len(s.idx);N=len(s.cols);eq=np.ones(T);E=1.0;un=np.zeros(N);av=np.zeros(N);cost=s.cost*cm;s.wins=[]
        last=first
        for i in range(first,T,28):
            px=s.O[i].copy(); bad=np.isnan(px); px[bad]=np.nan_to_num(s.Cf[i-1][bad])
            tg=np.zeros(N)
            if s.gate(i,u,g):
                L,S=(pick or s.picks)(i,w,u,sw)
                if len(L) and len(S):
                    if side>=0: tg[L]=E*.5/len(L)
                    if side<=0: tg[S]=-E*.5/len(S)
            with np.errstate(divide="ignore",invalid="ignore"): nu=np.where(tg!=0,tg/px,0)
            d=nu-un; E-=np.nansum(np.abs(d)*px*cost)
            for j in np.flatnonzero(nu):
                if un[j]*nu[j]<=0: av[j]=px[j]
                elif abs(nu[j])>abs(un[j]): av[j]=(un[j]*av[j]+(nu[j]-un[j])*px[j])/nu[j]
            un=nu; J=np.flatnonzero(un); e=min(i+28,T)
            prev=px[J].copy(); live=np.ones(len(J),bool)
            for t in range(i,e):
                if len(J)==0: eq[t]=E;continue
                p=s.Cf[t][J]; 
                hit=np.zeros(len(J),bool)
                if stop:
                    h=s.H[t][J]; hit=live&(un[J]<0)&(h>=av[J]*(1+stop))
                    if hit.any():
                        o=s.O[t][J] if t>i else px[J]; p=p.copy(); p[hit]=np.maximum(o,av[J]*(1+stop))[hit]*(1+sl)
                if getattr(s,"fill",None) and hit.any():
                    for q in np.flatnonzero(hit): p[q]=s.fill(t,J[q],av[J[q]]*(1+stop),p[q])
                E+=np.sum((un[J]*(p-prev))[live]); E-=np.sum((un[J]*s.F[t][J]*rate*prev)[live])
                if getattr(s,"by",None) is not None:
                    k=J[live]; s.by[s.idx[t].year-2020,k]+=((un[J]*(p-prev))-(un[J]*s.F[t][J]*rate*prev))[live]/E; s.held.append((t,k,un[J][live]>0))
                dead=live&(t>=s.lastbar[J])&(t<T-1)&~hit; x=hit|dead
                if x.any(): E-=np.sum(np.abs(un[J][x])*p[x]*cost[J][x]); live&=~x; un[J[x]]=0
                prev=p; eq[t]=E
        return eq
    def version(s,w,u,sw,stop,g,off=0,comb="sum",**k):
        q=np.array([s.sub(w,u,sw,stop,g,s.t0+off+7*a,**k) for a in range(4)])
        if comb=="sum": a=q.mean(0); r=np.r_[0,a[1:]/a[:-1]-1]
        else: r=np.r_[0,(q[:,1:]/q[:,:-1]-1).mean(0)]
        return pd.Series(r,index=s.idx)[s.t0:]
GRID=list(itertools.product((30,90,180),(100,200),(.2,.4),(.5,0),("always","bull","bear","broad","narrow")))
def stats(r):
    r=r.dropna();e=(1+r).cumprod();return dict(cagr=round(100*(e.iloc[-1]**(365/len(r))-1),1),sh=round(r.mean()/r.std()*365**.5,2) if r.std()>0 else 0,dd=round(100*(1-e/np.maximum(e.cummax(),1)).max(),1),yrs=" ".join(f"{y}:{100*((1+x).prod()-1):+.0f}" for y,x in r.groupby(r.index.year)))
def chain(V,k=5,a=2022,b=2026,pool=None,log=False):
    X=V if pool is None else V[pool]; o=[]
    for y in range(a,b+1):
        p=X[X.index.year<y]; sh=(p.mean()/p.std()).fillna(-9); c=sh.nlargest(k).index
        if log:print(y,[str(z) for z in c])
        o.append(X.loc[X.index.year==y,c].mean(axis=1))
    return pd.concat(o)
