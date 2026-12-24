"""Own rebuild, part 2: facts, walk-forward weights, scores by moment, daily account. Written before the lab's code was opened."""
import numpy as np, pandas as pd, sys, pickle, warnings; warnings.filterwarnings('ignore')
from scipy.optimize import nnls
Z=np.load('data/b.npz',allow_pickle=True); g=lambda k:Z[k]
days=pd.DatetimeIndex(g('days')); O,C,AF,RS=[g(k).astype(float) for k in('O','C','AF','RS')]; sig,ent,fms,codes,EP,rev,rpy,PD_,per=[g(k) for k in('sig','ent','fms','codes','EP','rev','rpy','PD','per')]
V=g('sV'); D,N=O.shape; M=len(per); P0=[str(x) for x in per]
Cf=pd.DataFrame(C).ffill().values; PA=Cf*AF; lastbar=np.array([np.flatnonzero(np.isfinite(C[:,j]))[-1] if np.isfinite(C[:,j]).any() else -1 for j in range(N)])
NAMES=['sue','rec','acc1','yoy','ep','mom6','gapfast','ssd','st2','y3','y12','cons','lny','rec60','rev1','mom12','quiet']
def salesfacts():
    F={}; r,p=rev,rpy
    yoy=np.where(p>0,r/p-1,np.nan); F['yoy']=yoy
    def roll(fn,a,w,minp,lag=1):
        o=np.full_like(a,np.nan)
        for m in range(M):
            h=a[max(0,m-lag+1-w):m-lag+1]
            if len(h)>=minp:
                n=np.isfinite(h).sum(0); o[m]=np.where(n>=minp,fn(h,0),np.nan)
        return o
    F['sue']=(yoy-roll(np.nanmean,yoy,12,12))/roll(lambda h,a:np.nanstd(h,0,ddof=1),yoy,12,12)
    F['rec']=r/roll(np.nanmax,r,24,24); F['rec60']=r/roll(np.nanmax,r,60,24)
    def gr(k,lag): 
        a=roll(np.nansum,r,k,k,lag); b=roll(np.nansum,p,k,k,lag); return np.where(b>0,a/b-1,np.nan)
    F['acc1']=yoy-gr(3,1); F['y3']=gr(3,0); F['y12']=gr(12,0); F['gapfast']=F['y3']-F['y12']
    lr=np.full_like(r,np.nan); lr[1:]=np.log(np.where(r[1:]>0,r[1:],np.nan)/np.where(r[:-1]>0,r[:-1],np.nan))
    sd=roll(lambda h,a:np.nanstd(h,0),lr,36,24); s=np.full_like(r,np.nan); s[36:]=lr[36:]-(lr[24:-12]+lr[12:-24]+lr[:-36])/3; F['ssd']=s/sd
    F['st2']=np.full_like(r,np.nan); F['st2'][12:]=yoy[12:]+yoy[:-12]
    up=np.zeros_like(r); up[1:]=yoy[1:]>yoy[:-1]; pos=(yoy>0)*1.
    F['cons']=roll(np.nansum,np.where(np.isfinite(yoy),pos+up,np.nan),6,6,0)
    yp=yoy.copy(); feb=np.array([x.endswith('-02') for x in P0]); i=np.flatnonzero(feb); yp[i]=(r[i]+r[i-1])/(p[i]+p[i-1])-1
    F['lny']=yp-roll(np.nanmedian,yp,12,12); return F
SF=salesfacts()
def pricefacts(d,t):
    """known the evening before day index d; t = last signal month whose close is known"""
    y=d-1; f={}
    f['ep']=EP[t]*(C[sig[t]]*1.)/Cf[y]
    for k,n in(('mom6',126),('mom12',252),('rev1',22)): f[k]=PA[y]/PA[y-n]-1 if y>=n else np.full(N,np.nan)
    f['rev1']=-f['rev1']; f['quiet']=-V[t]; return f
def rank(x,ref):
    s=np.sort(ref[np.isfinite(ref)]); return np.where(np.isfinite(x),(np.searchsorted(s,x,'left')+np.searchsorted(s,x,'right'))/2/max(len(s),1),.5)
pm={p:i for i,p in enumerate(P0)}
def fact(d,t,m):
    f=pricefacts(d,t); f.update({k:SF[k][m] for k in SF}); el=(V[t]>=1e7)&np.isfinite(SF['sue'][m])&np.isfinite(SF['rec'][m]); return np.array([f[k] for k in NAMES]),el
def panel():
    """monthly ranks and next-month excess return, both boards, for the weights"""
    out={}
    for t in range(14,len(fms)):
        m=pm.get(str(pd.Period(fms[t])-1)); X,el=fact(ent[t],t,m)
        R=np.array([rank(np.where(el,x,np.nan),x[el]) for x in X]); y=None
        if t+1<len(fms):
            a=np.where(np.isfinite(O[ent[t]]),O[ent[t]],Cf[ent[t]])*AF[ent[t]]; b=np.where(np.isfinite(O[ent[t+1]]),O[ent[t+1]],Cf[ent[t+1]])*AF[ent[t+1]]; y=b/a-1
            y=np.where(lastbar<ent[t+1],-.3,y)
        out[t]=(R,el,y)
    return out
def weights(PN,lam=20.,embargo=1):
    W={}; co={}; 
    for t,(R,el,y) in PN.items():
        if y is None: continue
        k=el&np.isfinite(y); X=R[:,k].T-.5; z=np.clip(y[k]-y[k].mean(),-.5,1.); co[t]=(np.linalg.solve(X.T@X+lam*np.eye(17),X.T@z),X.T@X,X.T@z)
    mix=np.zeros(17); mix[:6]=1/6; four=np.zeros(17); four[:4]=.25; sue=np.zeros(17); sue[0]=1; u=lambda w:w/np.linalg.norm(w)
    for Y in range(2014,2028):
        ts=[t for t in co if fms[t+embargo]<f'{Y}-01'] if embargo else [t for t in co if fms[t]<f'{Y}-01']   # outcome of month t ends at entry t+1
        if len(ts)<8: continue
        fm=np.mean([co[t][0] for t in ts],0); A=sum(co[t][1] for t in ts); b=sum(co[t][2] for t in ts); L=np.linalg.cholesky(A+1e-6*np.eye(17)); po=nnls(L.T,np.linalg.solve(L,b))[0]
        W[Y]={'sue':sue,'four':four,'mix':mix,'fm':fm,'pos':po,'blend':u(fm)+u(mix),'blendp':u(po)+u(mix)}
    return W
SC=['sue','four','mix','fm','pos','blend','blendp']
def tick(p): return np.select([p<10,p<50,p<100,p<500,p<1000],[.01,.05,.1,.5,1.],5.)
def scores(W,speed=True,start='2014-01',delay=0,minref=60,rerank=False):
    """list of (day, S[7,N]) whenever something changes; ranks taken against names that have published"""
    ch=[]; cur=np.full((7,N),np.nan); last=None
    for t in range(fms.tolist().index(start),len(fms)):
        m=pm[str(pd.Period(fms[t])-1)]; a=ent[t-1]+1; e=ent[t]; pd_=PD_[m]
        seen=np.zeros(N,bool); ref=None
        evd=sorted(set(int(x) for x in pd_[np.isfinite(pd_)] if a<=x<e)) if speed else []
        for d in evd+[e]:
            dd=d if d==e else d+delay
            tk=t if d==e else t-1
            X,el=fact(d,tk,m); 
            if d<e: new=(pd_==d)&~seen
            else: new=~seen&~(pd_>e)
            if rerank and d==e: new=~(pd_>e)
            seen|=new; w=W.get(int(str(days[d])[:4])) 
            if w is None: continue
            base=el&seen
            if base.sum()<minref and last is not None: refX=last
            else: refX=X[:,base]
            j=np.flatnonzero(new&el); cur=cur.copy()
            cur[:,new]=np.nan
            if d==e: cur[:,~seen]=np.nan
            if len(j):
                RK=np.array([rank(X[i,j],refX[i]) for i in range(17)])-.5
                for q,s in enumerate(SC): cur[q,j]=w[s]@RK
            ch.append((dd,cur,d==e))
        last=X[:,el&seen]
    out={}
    for d,s,e in ch: out[d]=(s,e or (d in out and out[d][1]))
    return out
def lim(d): return .07 if days[d]<pd.Timestamp('2015-06-01') else .10
def run(sc,q,K,keep,lots=True,cap0=3.2e6,cx=1.,slip=0.,minfee=20.,comm=.001,tax=.003,trades=None,floor=0,maxsize=None,trim=True,fixed=True,capcost=0.,acct=3.2e6,lotpx=None):
    ds=sorted(sc); d0=ds[0]; u=np.zeros(N); cash=cap0; eq=np.full(D,np.nan); cost={}; cur=None
    for d in range(d0,D):
        reb=False
        if d in sc: cur=sc[d][0][q]; reb=sc[d][1]; order=np.argsort(-np.where(np.isfinite(cur),cur,-9),kind='stable'); nn=np.isfinite(cur).sum(); rk=np.empty(N,int); rk[order]=np.arange(N); order=order[:min(nn,keep*K+60)]; out=~np.isfinite(cur)|(rk>=keep*K)
        op=O[d]; cp=Cf[d-1]; ok=np.isfinite(op)&np.isfinite(C[d])&np.isfinite(cp); raw=op*RS[d]; L=lim(d); mv=op/cp-1; tk=tick(raw)/raw
        cb=ok&(mv<L-.006); cs=ok&(mv>-L+.006)
        h=np.flatnonzero(u>0); 
        for j in h:                                 # vanished
            if lastbar[j]<d-1 and lastbar[j]<D-15 and d-lastbar[j]>5: cash+=u[j]*PA[lastbar[j],j]*.7; u[j]=0
        px=np.where(ok,op,cp)*AF[d]
        E=cash+(u*np.where(u>0,px,0)).sum(); sf=acct/E if fixed else 1.  # orders sized as if the account held acct NT$ that day
        def sell(j,units):
            nonlocal cash
            v=units*px[j]*(1-cx*tk[j]-slip); cash+=v-cx*max(minfee/sf,comm*v)-cx*tax*v; u[j]-=units
        def buy(j,val):
            nonlocal cash
            val=min(val,cash/(1+cx*(comm+tk[j])+slip)); 
            if lots: n=np.floor(val*sf/raw[j]/1000+1e-9); val=n*1000*raw[j]/sf
            if val<=1: return False
            pay=val*(1+cx*tk[j]+slip); cash-=pay+cx*max(minfee/sf,comm*pay); u[j]+=val/px[j]; return True
        h=np.flatnonzero(u>0)
        for j in h:
            if out[j] and cs[j]:
                if trades is not None: trades.append((j,cost[j][0],d,px[j]*(1-tk[j]-slip)*(1-comm-tax)/cost[j][1]-1))
                sell(j,u[j]); u[j]=0
        h=np.flatnonzero(u>0); slot=E/K
        if reb and trim:
            for j in h:
                v=u[j]*px[j]; x=v-slot
                if x>0 and cs[j]:
                    n=x/px[j] if not lots else np.floor(x*sf/raw[j]/1000)*1000*raw[j]/px[j]/sf
                    if n>0: sell(j,n)
            for j in h:
                x=slot-u[j]*px[j]
                if x>(0.02*slot) and cb[j] and not out[j]: buy(j,x)
        free=K-(u>0).sum()
        if free>0:
            for j in order:
                if free<=0 or cash<slot*.05: break
                if u[j]>0 or not cb[j]: continue
                if buy(j,slot): free-=1; cost[j]=(d,px[j]*(1+tk[j]+slip)*(1+comm))
        eq[d]=cash+(u*np.where(u>0,PA[d],0)).sum()
    s=pd.Series(eq,index=days)[d0:]; s=pd.concat([pd.Series([cap0],index=[days[d0-1]]),s]); return s.pct_change().iloc[1:]
def st(r): 
    r=r.dropna(); e=(1+r).cumprod(); y=(r.index[-1]-r.index[0]).days/365.25; return round((e.iloc[-1]**(1/y)-1)*100,1),round(r.mean()/r.std()*245**.5,2),round((1-e/np.maximum(e.cummax(),1)).max()*100,1)
def yrs(r): return ' '.join(f'{y}:{(np.prod(1+x)-1)*100:.0f}' for y,x in r.groupby(r.index.year))
VS=[(q,K,k) for q in range(7) for K in(10,20,40) for k in(1,2,4,8)]
def chain(Rs,first=2015):
    X=pd.DataFrame(Rs); out=[]; pick={}
    for Y in range(first,2027):
        p=X[X.index.year<Y]; sh=p.mean()/p.std(); v=sh.idxmax(); pick[Y]=v; out.append(X[v][X.index.year==Y])
    return pd.concat(out),pick
if __name__=='__main__':
    mode=sys.argv[1]; kw={}; rk={}
    emb=1
    if mode=='grow': rk=dict(fixed=False)
    if mode=='slip': rk=dict(slip=.005)
    if mode=='month': kw=dict(speed=False)
    if mode=='late1': kw=dict(delay=1)
    if mode=='rerank': kw=dict(rerank=True)
    if mode=='x2': rk=dict(cx=2.)
    if mode=='nolot': rk=dict(lots=False)
    PN=panel(); W=weights(PN,embargo=emb); sc=scores(W,**kw); Rs={}
    for v in VS: Rs[f'{SC[v[0]]}/{v[1]}/{v[2]}']=run(sc,*v,**rk)
    pd.DataFrame(Rs).to_pickle(f'data/all_{mode}.pkl'); c,p=chain(Rs); print(mode,'chain',st(c),yrs(c)); print(p); print(pd.Series({k:st(r[r.index.year>=2015])[1] for k,r in Rs.items()}).describe().round(2).to_dict()); a=pd.DataFrame({k:st(r[r.index.year>=2015]) for k,r in Rs.items()}).T; print(a.loc[['mix/20/2','mix/20/4','fm/10/8','fm/20/4','fm/40/4','blendp/40/4','blend/20/4','four/20/4','sue/20/4']].to_string())
    print('2027 weights',dict(zip(NAMES,np.round(W[2026]['fm']*100,1)))); c.to_pickle(f'data/chain_{mode}.pkl')
