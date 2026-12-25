"""Independent rebuild of the Nasdaq Day Book in shares from its description. Written before the lab's code was opened."""
import numpy as np, pandas as pd
from pathlib import Path
H=Path(__file__).resolve().parent
HALF=set("2017-07-03 2017-11-24 2018-07-03 2018-11-23 2018-12-24 2019-07-03 2019-11-29 2019-12-24 2020-11-27 2020-12-24 2021-11-26 2022-11-25 2023-07-03 2023-11-24 2024-07-03 2024-11-29 2024-12-24 2025-07-03 2025-11-28 2025-12-24 2026-11-27 2026-12-24".split())
P0=680.  # the lab's share price for sizes and cents

def load(s, off=0):
    z=np.load(H/f"data/{s}.npz"); d=pd.DatetimeIndex(z["days"]); y=pd.read_parquet(H/f"data/{s}_yahoo.parquet")
    c=pd.DataFrame(z["c"]).ffill(axis=1).to_numpy()
    o=pd.DataFrame(z["o1"] if off else z["o"]).bfill(axis=1).to_numpy(); o=np.where(np.isnan(o),c,o)
    vw=np.nancumsum(z["pv"],1)/np.nancumsum(z["v"],1)
    div=y["Dividends"].reindex(d).fillna(0).to_numpy(); off_c=y["Close"].reindex(d).to_numpy(); off_c=np.where(np.isnan(off_c),c[:,-1],off_c)
    half=np.array([x.strftime("%Y-%m-%d") in HALF for x in d])
    off_c=np.where(half,off_c,off_c)
    return dict(d=d,c=c,o=o,vw=vw,div=div,off=off_c,op=z["o"][:,0],yo=y["Open"].reindex(d).to_numpy(),half=half)

def pieces(S):
    """Wanted position of the band and of the fade during each bar (columns 0..77), the late-selling share, on full sessions only."""
    d,c=S["d"],S["c"]; full=np.flatnonzero(~S["half"]); n=len(d)
    ab=np.abs(c/S["op"][:,None]-1); band=np.zeros((n,78)); fade=np.zeros((n,78)); z=np.full(n,np.nan); valid=np.zeros(n,bool)
    for i,t in enumerate(full):
        if i<15: continue
        noise=ab[full[i-14:i]].mean(0); p,q=full[i-1],full[i-2]
        dv=lambda a,b: S["div"][a+1:b+1].sum()                 # dividends that went ex after session a, up to b
        prev=S["off"][p]-dv(p,t); prevprev=S["off"][q]-dv(q,p)
        z[t]=(S["off"][p]/prevprev-1)/noise[77]
        op=S["op"][t]; hi,lo=max(op,prev),min(op,prev); pos=np.zeros(78)
        for start in range(6):
            for w in (.5,.75,1,1.25):
                h=0
                for j in range(5+start,77,6):
                    x=c[t,j]
                    if (h>0 and x<S["vw"][t,j]) or (h<0 and x>S["vw"][t,j]): h=0
                    if 570+5*(j+1)<=930:
                        if x>hi*(1+w*noise[j]): h=1
                        elif x<lo*(1-w*noise[j]): h=-1
                    pos[j+1:j+7]+=h/24
        band[t]=pos*(1 if z[t]>-1 else .5 if z[t]>-1.5 else 0); fade[t]=-pos*float(z[t]<-1.5 and op<prev); valid[t]=True
    def share(e): return (c[:,e][:,None]<c[:,[e-3,e-6,e-12,e-24]]).mean(1)   # bar closes 15,30,60,120 minutes earlier
    return band,fade,valid,share(74),share(77),z

def daypnl(pos,S,cost):  # fractional, bar j position from the open of bar j to the open of the next; last bar to the 16:00 close
    f=np.c_[S["o"],S["off"]]; r=(pos*np.diff(f,axis=1)).sum(1); tr=np.abs(np.diff(np.c_[np.zeros(len(pos)),pos,np.zeros(len(pos))],axis=1)).sum(1)
    return (r-tr*cost)/S["op"]

def weights(P,days,kinds,start=2020):
    """P: name -> daily net return on usable days (nan elsewhere). kinds: groups that add to 1. Each January, all earlier years."""
    W={}
    for y in range(start,2027):
        m=days.year<y; W[y]={}
        for g in kinds:
            raw={k:max(0,np.nanmean(P[k][m])/np.nanvar(P[k][m])) for k in g}; s=sum(raw.values()) or 1
            W[y].update({k:v/s for k,v in raw.items()})
    return W

def fees(sh,px,day,sell,slip,mult=1.):
    """IBKR tiered for one order of sh shares."""
    if sh==0: return 0.
    c=max(.35,.0035*sh)+.0032*sh+slip*sh
    if sell:
        y=day.year; sec={2017:23.1,2018:13,2019:20.7,2020:22.1,2021:5.1,2022:22.9,2023:8,2024:27.8,2025:0 if day.month>5 else 27.8,2026:0 if day<pd.Timestamp("2026-04-04") else 20.6}[y]*1e-6
        c+=sec*sh*px+.000166*sh
    return c*mult

def step(want,theta):
    held=0.; out=np.zeros(len(want))
    for j,w in enumerate(want):
        if abs(w-held)>=theta-1e-12 or (w==0 and held!=0): held=w
        out[j]=held
    return out

def run(eq,day=True,night=True,theta=.25,spyk=.8,mult=1.,price=P0,off=0,ret=False,wset=None,late_night=False,dslip=.01,nslip=.005,Q=None,S=None,lev=1.):
    Q=Q or load("QQQ"); S=S or load("SPY"); QF=load("QQQ",1) if off else Q
    bq,fq,vq,sq,sq16,zq=PQ if Q is GQ else pieces(Q); bs,fs,vs,ss,ss16,zs=PS if S is GS else pieces(S); d=Q["d"]; n=len(d)
    P={"bQ":daypnl(bq,Q,.01),"bS":daypnl(bs,S,.01),"fQ":daypnl(fq,Q,.01),"fS":daypnl(fs,S,.01)}
    for k in P: P[k]=np.where(vq,P[k],np.nan)
    def nt(X,sh):  # night into day t from t-1
        r=np.full(n,np.nan); i=np.arange(1,n); r[i]=(X["op"][i]+.85*X["div"][i])/X["off"][i-1]-1; own=np.r_[np.nan,sh[:-1]]; r=r*own-np.where(own>0,2*.01/X["op"],0)*own; r[np.r_[True,X["half"][:-1]]]=np.nan; return r
    P["nQ"],P["nS"]=nt(Q,sq),nt(S,ss)
    W=wset or weights(P,d,[("bQ","bS"),("fQ","fS"),("nQ","nS")])
    rows=[]; carry=0; o=np.c_[QF["o"],Q["off"]]
    for t in range(n):
        if d[t].year<2020: continue
        w=W[d[t].year]; k=(price/Q["op"][t]) if price else 1.; px=price or Q["op"][t]; g=0.; c=0.; orders=0; turn=0.
        # night position carried in: sold at the open auction
        if carry:
            g+=carry*(Q["op"][t]+.85*Q["div"][t]-Q["off"][t-1])*k0; c+=fees(carry,px,d[t],True,nslip,mult); orders+=1; turn+=carry
        carry=0; held=np.zeros(78,int)
        if day and vq[t]:
            want=lev*(w["bQ"]*bq[t]+w["fQ"]*fq[t]+spyk*(w["bS"]*bs[t]+w["fS"]*fs[t]))
            held=np.trunc(step(want,theta)*eq/px+1e-9).astype(int); x=np.diff(np.r_[0,held])
            g+=float((held*np.diff(o[t])).sum())*k
            for j in np.flatnonzero(x): c+=fees(abs(x[j]),px,d[t],x[j]<0,dslip,mult); orders+=1; turn+=abs(x[j])
        nxt=0
        if night and not Q["half"][t] and t+1<n:
            nw=w["nQ"]*(sq16 if late_night else sq)[t]+spyk*w["nS"]*(ss16 if late_night else ss)[t]
            if nw>=theta: nxt=int(nw*eq/px+1e-9)
        x=nxt-held[-1]
        if x: c+=fees(abs(x),px,d[t],x<0,nslip,mult); orders+=1; turn+=abs(x)
        carry=nxt; k0=k
        rows.append((d[t],(g-c)/eq,g/eq,c/eq,orders,turn*px/eq,int(np.any(held))))
    R=pd.DataFrame(rows,columns="date ret gross cost orders turn traded".split()).set_index("date")
    return (R,W,P) if ret else R

def rd(x,n): return round(float(x),n)
def stat(r):
    e=(1+r).cumprod(); y=len(r)/252; return dict(cagr=rd((e.iloc[-1]**(1/y)-1)*100,1),sh=rd(r.mean()/r.std()*252**.5,2),dd=rd(((e/e.cummax().clip(lower=1))-1).min()*100,1))
def years(r): return " ".join(f"{y} {((1+x).prod()-1)*100:+.1f}" for y,x in r.groupby(r.index.year))
GQ,GS=load("QQQ"),load("SPY"); PQ,PS=pieces(GQ),pieces(GS)
if __name__=="__main__":
    R,W,P=run(13500,night=False,Q=GQ,S=GS,ret=True)
    print({y:{k:round(float(v),2) for k,v in w.items()} for y,w in W.items()})
    for nm,kw in {"day 13.5k":dict(eq=13500,night=False),"day 13.5k 2x cost":dict(eq=13500,night=False,mult=2),"day 13.5k real price":dict(eq=13500,night=False,price=None),
                  "whole 25k":dict(eq=25000),"whole 25k 2x":dict(eq=25000,mult=2),"night 25k":dict(eq=25000,day=False),"whole 25k real price":dict(eq=25000,price=None)}.items():
        R=run(Q=GQ,S=GS,**kw); r=R.ret; print(nm,stat(r),"23-26",stat(r[r.index.year>2022]),"|",years(r),"| ord/day",round(R.orders.mean(),2),"traded",int(R.traded.sum()),"cost%/y",round(R.cost.mean()*25200,1))
        lab={"day 13.5k":"day_half_on_top","whole 25k":"nasdaq_day_shares"}.get(nm)
        if lab:
            r.to_csv(H/f"data/mine_{lab}.csv"); L=pd.read_csv(H.parent/f"nq_shares/returns_{lab}.csv",index_col=0,parse_dates=True).ret; j=pd.concat([r,L],axis=1,keys=["m","l"]).dropna()
            print("   lab",stat(L),years(L),"rows",len(L),len(r),"corr",round(j.corr().iloc[0,1],3),"worst gaps",(j.m-j.l).abs().nlargest(4).round(4).to_dict())
