"""Own rebuild of the new-venue listing fade: events, trades with hourly marks, 128-version rolling choice."""
import warnings; warnings.filterwarnings("ignore")
import re, itertools, numpy as np, pandas as pd
from load import *
from cascade import members, J, S, op, cl, qv, fu, st, yr
hi=mm("high"); N=len(T); T0=T.tz_localize(None)
base=lambda s: re.sub(r"^(1000000|1000|1M)(?=[A-Z])","",s[:-4])
B2S={}
for s in S: B2S.setdefault(base(s),[]).append(s)
first=np.array([np.argmax(np.isfinite(np.asarray(op[:,j]))) for j in range(len(S))])
def events(path=R/"scripts/research/round19/events/data/venue_first.csv",shift=0,skip=()):
    v=pd.read_csv(path,parse_dates=["first"]); E=[]
    for ven,c,f in v.itertuples(index=False):
        for s in B2S.get(c,[]):
            i=T0.searchsorted(f.normalize()+pd.Timedelta(days=2 if ven=="bithumb" else 1))+shift; j=J[s]
            if i<100 or i>=N-1 or (ven,c) in skip: continue
            if i-first[j]<21*24 or not np.isfinite(op[i,j]): continue
            q=np.nansum(np.asarray(qv[i-72:i,j])); 
            if q<3e6: continue
            E.append((i,ven[0].upper(),s,j,float(cl[i-1,j]/op[i-72,j]-1),q))
    return pd.DataFrame(E,columns="i ven sym j jump qv".split()).sort_values(["i","qv"],ascending=[True,False]).reset_index(drop=True)
HP={}
def hedge(i,H):
    if i not in HP:
        x=min(i+30*24,N-1); m=members(i,41,100); p0=np.asarray(op[i,m],float); ok=np.isfinite(p0); m=m[ok]; p0=p0[ok]
        if len(m)<10: HP[i]=None; return None
        HP[i]=(pd.DataFrame(np.vstack([np.asarray(op[i:x+1,m],float)])).ffill().to_numpy()/p0).mean(1)
    return None if HP[i] is None else HP[i][:H+1]
def leg(e,H,hed,stop,c1=.0015,c2=.001):
    """value path of one short per $1, hourly from entry (0) to exit"""
    i,j=int(e.i),int(e.j); x=min(i+H*24,N-1); o=pd.Series(np.asarray(op[i:x+1,j],float)).ffill().to_numpy(); p0=o[0]; h=np.asarray(hi[i:x,j],float); n=len(o)-1
    f=np.concatenate([[0],np.cumsum(np.asarray(fu[i+1:x+1,j],float)*o[1:]/p0)]); v=1-o/p0+f       # short receives positive funding
    hit=np.where(h>=1.3*p0)[0] if stop else []
    if len(hit): k=hit[0]+1; px=max(1.3*p0,o[hit[0]])*1.01; v=v[:k+1].copy(); v[k]=1-px/p0+f[k]; n=k
    v=v-c1; v[-1]-=c1*(1-v[-1])
    if hed:
        g=hedge(i,n)
        if g is None: return None
        g=g[:n+1]; g=np.pad(g,(0,n+1-len(g)),"edge"); v=v+(g-1)-c2-.0003*np.arange(n+1)/24; v[-1]-=c2
    return v
def book(E,H,hed=True,stop=True,jump=None,vens="UBC",size=.1,cap=1.,mult=1.,lo=None,**k):
    e=E[E.ven.isin(list(vens))]; e=e[e.jump>.1] if jump else e
    days=np.arange(0,N,24); pos=[]; eq=1.; out=np.zeros(len(days)); tr=[]; by={i:g for i,g in e.groupby("i")}
    ent=sorted(by); 
    byday={}
    for i in ent: byday.setdefault(i//24,[]).append(i)
    for d in range(len(days)-1):
        a=days[d]; pnl=0
        for i in byday.get(d,[]):
            for r in by[i].itertuples():
                if any(p[0]==r.sym for p in pos) or len(pos)>=round(cap/size): continue
                v=leg(r,H,hed,stop,c1=.0015*mult,c2=.001*mult)
                if v is None: continue
                pos.append((r.sym,i,size*eq,v)); tr.append((T0[i],r.ven,r.sym,v[-1],len(v)-1,r.qv))
        keep=[]
        for s,i,z,v in pos:
            k0,k1=max(a-i,0),a+24-i; p0=v[min(k0,len(v)-1)] if a>i else 0; pnl+=z*(v[min(k1,len(v)-1)]-p0)
            if k1<len(v)-1: keep.append((s,i,z,v))
        pos=keep; out[d]=pnl/eq; eq+=pnl
    return pd.Series(out,index=T0[days]),pd.DataFrame(tr,columns="t ven sym ret hrs qv".split())
GRID=list(itertools.product(("U","B","UB","UBC"),(3,7,14,30),(True,False),(True,False),(False,True)))
def roll(E,**k):
    R={g:book(E,g[1],g[2],g[3],g[4],g[0],**k) for g in GRID}; ch=[]; tr=[]; pk={}
    for y in range(2022,2028):
        s={g:(x[0][:str(y-1)].mean()/x[0][:str(y-1)].std() if x[0][:str(y-1)].std()>0 else -9) for g,x in R.items()}; g=max(s,key=s.get); pk[y]=g
        if y<2027: ch.append(R[g][0][str(y)]); q=R[g][1]; tr.append(q[q.t.dt.year==y])
    return pd.concat(ch),pk,pd.concat(tr),R
if __name__=="__main__":
    E=events(); print("events",len(E),E.groupby([T0[E.i].year,"ven"]).size().unstack().to_dict("index"))
    c,pk,tr,G=roll(E); print("picks (venue,H,hedge,stop,jump)",pk); print("ROLL",st(c),yr(c)); c.rename("ret").rename_axis("date").to_csv(D/"venue_roll.csv"); tr.to_csv(D/"venue_trades.csv",index=False)
    print("trades",len(tr),"mean",round(100*tr.ret.mean(),2),"w/o best 10",round(100*tr.ret.sort_values()[:-10].mean(),2)); print(tr.groupby(tr.t.dt.year).ret.agg(["size","mean","median"]).round(3).to_string())
    c2,p2,_,_=roll(E,mult=2.); print("2x cost",st(c2),yr(c2))
    print("without 2025",st(c[c.index.year!=2025])["cagr"])
    for nm,g in (("lab 22-24 pick",("U",3,True,False,False)),("U3 stop",("U",3,True,True,False)),("UB3 stop",("UB",3,True,True,False)),("UBC30 stop hedge",("UBC",30,True,True,False)),("UBC30 stop nohedge",("UBC",30,False,True,False)),("UBC14 stop hedge",("UBC",14,True,True,False)),("UBC14 stop nohedge",("UBC",14,False,True,False)),("UBC7",("UBC",7,True,True,False))): x=G[g][0]["2022":]; print(nm,st(x),yr(x),"pre",yr(G[g][0][:"2021"]))
    s=pd.DataFrame({g:x[0]["2022":].pipe(st) for g,x in G.items()}).T; print("all 128 versions 2022+: positive",(s.cagr>0).sum(),"median cagr",s.cagr.median(),"median sharpe",s.sh.median())
    for sh in (6,24): x,_,_,_=roll(events(shift=sh)); print("late",sh,"h",st(x),yr(x))
