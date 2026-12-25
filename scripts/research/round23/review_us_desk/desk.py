"""My one-account simulator for the US Desk. Written before opening the lab's code. Everything in shares of today's opening equity; lots keep their own value and are never resized."""
import numpy as np,pandas as pd; from pathlib import Path
H=Path(__file__).resolve().parent; R=H.parents[1]; days=np.load(R/"round19/us_factory/data/meta.npz")["days"]; T=len(days); yr=days.astype("datetime64[Y]").astype(int)+1970
_q=np.load(R/"round21/review_filing_drift_2/data/ev.npz"); iwm,iwo,spy=_q["iwm"],_q["iwo"],_q["spy"]
b=pd.read_csv(H.parents[3]/"data/cache/learn/fundamentals/fred-DTB3.csv"); b=pd.Series(pd.to_numeric(b.iloc[:,1],errors="coerce").values,pd.to_datetime(b.iloc[:,0])).dropna(); bill=b.reindex(pd.to_datetime(days),method="ffill").values/100; TB=np.r_[0,bill[:-1]*np.diff(days).astype(int)/365]
E_=pd.read_parquet(H/"data/evt.parquet"); RR=np.load(H/"data/pre.npz")["r"]; _a=np.load(H.parent/"us_desk/data/acct.npz"); EON,EID=_a["eON"].astype("f8"),_a["eID"].astype("f8"); S0=int(np.searchsorted(days,np.datetime64("2014-01-01")))
BANDS=((5e7,3e8),(3e8,2e9),(5e7,2e9)); VER=[(b,c,h,n) for b in range(3) for c in (.97,.98,.99) for h in (10,21,42) for n in (10,20)]
li=np.cumsum(np.log1p(iwm))-np.cumsum(np.log1p(spy))
def flag(w): return np.ones(T) if w==0 else np.r_[np.zeros(w),(li[w:]<li[:-w])*1.]
F={w:flag(w) for w in (0,21,63)}; HEDGE=np.where(yr<2020,F[21],np.where(yr<2026,F[63],1.))     # state known on the evening t, used for day t+1; the claimed form by year
HEDGE=np.r_[HEDGE[1:]*0+np.where(yr[1:]<2020,F[21][:-1],np.where(yr[1:]<2026,F[63][:-1],1.)),0]   # HEDGE[t]: form of the year of t+1, signal of evening t
def fresh(age,none_ok): return (age<=2)|((age>63) if none_ok else False)
def fdlots(none_ok=False,ev=None):
    """per version the ordered events; returns per day the list of (event, version)"""
    e=E_[E_.fd&fresh(E_.age,none_ok)] if ev is None else ev; e=e.sort_values(["e0","g"],ascending=[True,False]); return e
def rdw(e,cols=("z","s","g"),cuts=(.90,.95,.98),ns=(5,10,20)):
    w=np.zeros(len(e)); d=e.e0.values
    for k in cols:
        v=e[k].values.astype("f8"); o=np.lexsort((-np.where(np.isfinite(v),v,-9),d)); rk=np.empty(len(e),int); dd=d[o]; st=np.r_[0,np.flatnonzero(np.diff(dd))+1]; rk[o]=np.arange(len(e))-np.repeat(st,np.diff(np.r_[st,len(e)]))
        for c in cuts:
            for n in ns: w+=((v>c)&(rk<n))/n
    return w/(len(cols)*len(cuts)*len(ns))
def run(fd,rd=None,ses=None,hedge=HEDGE,cost=1.,size=1e5,rc=.0025,sc=.0020,rcap=.001,scap=.003,mg=(1.,.3,.5),s0=S0,oc=.001,full=False,grow=False,eng=0.,EW=None):
    """fd, rd, ses: event frames (rd and ses with column w). grow: False = the account is taken as $size every day (the lab), True = it starts at size and compounds, so order caps bind harder each year. mg: margin a dollar of small companies, of the IWM short, of report names"""
    g=lambda f:{int(k):v for k,v in f.groupby("e0").indices.items()} if f is not None else {}
    a={k:fd[k].values for k in("c","eo","hsc","g","mc")}; gi=g(fd); hc=(a["hsc"]+.0005)*cost
    if rd is not None: rc_,ro,rw,rv=rd.c.values,rd.eo.values,rd.w.values,np.nan_to_num(rd.dv20.values); gr=g(rd)
    if ses is not None: xc,xw,xv=ses.c.values,ses.w.values,np.nan_to_num(ses.dv20.values); gs=g(ses)
    Vb=np.array([BANDS[v[0]] for v in VER]); Vc=np.array([v[1] for v in VER]); Vh=np.array([v[2] for v in VER]); Vn=np.array([v[3] for v in VER])
    cash=1.; V=np.zeros(0); C=np.zeros(0,int); Q=np.zeros(0,int); X=np.zeros(0,int); K=np.zeros(0); cnt=np.zeros(54,int); held=set(); sh=0.; sesv=[]; ret=np.zeros(T); inv=np.zeros(T); rdr=np.zeros(T); ser=np.zeros(T); fdn=0; mm=np.zeros(T); ev_=np.zeros(5); eu=np.zeros(T); sv=0.; ntr=[0,0]; skipped=0
    def buy(idx,t,op,eq,room):
        nonlocal cash,V,C,Q,X,K,skipped
        nv,nc,nq,nx,nk=[],[],[],[],[]
        for q in idx:
            vs=np.flatnonzero((a["g"][q]>Vc)&(a["mc"][q]>=Vb[:,0])&(a["mc"][q]<Vb[:,1])&(cnt<Vn))
            for x in vs:
                if (x,a["c"][q]) in held: continue
                w=eq/(54*Vn[x]); 
                if w>min(cash,room): w=min(cash,room)
                if w<.2*eq/(54*Vn[x]): skipped+=1; continue
                cash-=w; room-=w; cnt[x]+=1; held.add((x,a["c"][q])); nv.append(w*(1-hc[q])*(1/(a["eo"][q]*(1+oc*cost)) if op else 1)); nc.append(a["c"][q]); nq.append(x); nx.append(t+Vh[x]); nk.append(hc[q])
        if nv: V=np.r_[V,nv]; C=np.r_[C,nc].astype(int); Q=np.r_[Q,nq].astype(int); X=np.r_[X,nx].astype(int); K=np.r_[K,nk]
        return room
    for t in range(s0,T):
        eq=cash+V.sum()+sum(v for _,v in sesv)+ev_.sum(); cash*=1+TB[t]; idx=gi.get(t,np.zeros(0,int)); op=np.isfinite(a["eo"][idx]) if len(idx) else np.zeros(0,bool)
        room=eq-(V.sum()+sum(v for _,v in sesv))*mg[0]-sh*mg[1]; old=len(V); room=buy(idx[op],t,True,eq,room)
        if eng:                                            # Engine A at the opening: evening weights, only money that is free
            sv=sum(v for _,v in sesv); lo=V.sum(); f=min(eng,max(0.,min(eq-lo-sv,(eq-lo*mg[0]-sh*mg[1]-sv*mg[2])/.9))/eq); w0=ev_*(1+EON[t]); w1=EW[t-1]*f*eq; cash-=w1.sum()-w0.sum()+.0005*cost*abs(w1-w0).sum(); ev_=w1*(1+EID[t]); eu[t]=w1.sum()/eq; room-=.9*w1.sum()
        if rd is not None and t in gr:                      # in and out the same day
            k=gr[t]; w=np.minimum(rw[k]*eq,rcap*rv[k]/size*(1 if grow else eq)); need=w.sum(); lim=max(0.,min(room/mg[2],cash+eq)); w=w*(min(1,lim/need) if need>0 else 1); p=(w*(1/ro[k]-1-rc*cost)).sum(); rdr[t]=p/eq; mm[t]=w.sum()/eq; ntr[0]+=(w>0).sum(); cash+=p
        if old: V[:old]*=1+RR[t,C[:old]]
        for c_,v in sesv: x=v*(1+RR[t,c_]-sc*cost); cash+=x; ser[t]+=(x-v)/eq
        sesv=[]; cash-=sh*iwm[t]+sh*.015/252; sh*=1+iwm[t]
        out=X<=t
        if out.any():
            cash+=(V[out]*(1-K[out])).sum()
            for x,c_ in zip(Q[out],C[out]): cnt[x]-=1; held.discard((x,c_))
            m=~out; V,C,Q,X,K=V[m],C[m],Q[m],X[m],K[m]
        e2=cash+V.sum()+ev_.sum(); room=e2-V.sum()*mg[0]-sh*mg[1]-.9*ev_.sum(); room=buy(idx[~op],t,False,e2,room)
        new=hedge[t]*V.sum(); cash-=abs(new-sh)*.0005*cost; sh=new
        if ses is not None and t in gs and t+1<T:
            k=gs[t]; w=np.minimum(xw[k]*e2,scap*xv[k]/size*(1 if grow else e2)); lim=max(0.,min(cash,room)); w=w*min(1,lim/max(w.sum(),1e-12)); sesv=[(c_,v) for c_,v in zip(xc[k],w) if v>0]; cash-=w.sum(); ntr[1]+=(w>0).sum()
        e3=cash+V.sum()+sum(v for _,v in sesv)+ev_.sum(); ret[t]=e3/eq-1; inv[t]=V.sum()/e3
    if full: return ret,dict(inv=inv,rd=rdr,se=ser,rdm=mm,n=ntr,skipped=skipped,eng=eu)
    return ret
sh_=lambda x:x.mean()/x.std()*252**.5
def st(n,r,a=2016,b=2026,show=True):
    m=(yr>=a)&(yr<=b); x=r[m]; c=np.cumprod(1+x); L=len(x)/252; by=[np.prod(1+r[yr==y])-1 for y in range(a,b+1)]; bb=a+int(np.argmax(by)); w=r[m&(yr!=bb)]; o=dict(cagr=100*(c[-1]**(1/L)-1),sh=sh_(x),shx=sh_(x-TB[m]),dd=100*(1-c/np.maximum.accumulate(np.r_[1,c])[1:]).max(),wo=100*(np.prod(1+w)**(252/len(w))-1),by=[round(100*y) for y in by])
    if show: print(f"{n:42s} {o['cagr']:5.1f}% Sh {o['sh']:.2f} (xs {o['shx']:.2f}) DD {o['dd']:.1f} wo best {o['wo']:.1f} |",*o["by"],flush=True)
    return o
def diff(n,a,b,y0=2016):
    m=yr>=y0; d=(a-b)[m]; k=a[m].std()/b[m].std(); x=(a-TB)[m]/k-(b-TB)[m]; print(f"   {n}: {d.mean()*25200:+.1f} a year t {d.mean()/d.std()*len(d)**.5:.1f}; equal swings {x.mean()*25200:+.1f} t {x.mean()/x.std()*len(x)**.5:.1f}",flush=True)
