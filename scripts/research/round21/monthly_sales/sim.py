"""Daily book on the latest published sales. A name's score changes the moment its own notice is out (or, for the monthly control, on the entry day of round 20's rule); trades at the next open."""
import numpy as np,pandas as pd,pathlib,warnings; warnings.simplefilter('ignore')
H=pathlib.Path(__file__).resolve().parent
def tick(p): return .01 if p<10 else .05 if p<50 else .1 if p<100 else .5 if p<500 else 1. if p<1000 else 5.
class D: pass
def load():
    z=np.load(H/'data/tw.npz'); d=D(); [setattr(d,k,z[k]) for k in z.files]; d.T,d.N=d.O.shape; d.M=len(d.months); d.entix=np.searchsorted(d.days,d.ent); d.sigix=np.minimum(np.searchsorted(d.days,d.sig),d.T-1)
    d.entix[np.isnat(d.ent)]=d.T; d.y=d.days.astype('datetime64[Y]').astype(int)+1970
    lim=np.where(d.days>=np.datetime64('2015-06-01'),.10,.07)[:,None]; pc=np.vstack([np.full(d.N,np.nan),d.RC[:-1]]); d.up=d.RO>=pc*(1+lim)*.995; d.dn=d.RO<=pc*(1-lim)*1.005
    C=pd.DataFrame(d.C).ffill(limit=250).values; d.CF=C; d.mom=np.full_like(C,np.nan); d.mom[126:]=C[126:]/C[:-126]-1
    d.V=np.nan_to_num(d.V); return d
FACTS=('sue','rec','acc1','yoy'); MORE=('gapfast','ssd','st2','y3','y12','cons','lny','rec60'); FL=['sue','rec','acc1','yoy','ep','mom6','gapfast','ssd','st2','y3','y12','cons','lny','rec60','rev1','mom12','quiet']
def prank(x):
    o=np.full(len(x),np.nan); k=np.isfinite(x)
    if k.any(): o[k]=pd.Series(x[k]).rank(pct=True).values
    return o
def orders(d,board=None,speed=True,kinds=('sue','four','mix'),amin=1e7,minpeers=60,m0=13,seed=None,lag=0,top=230,buy=None,extra=None,W=None):
    """for every day t: names in order of score as known before the open of day t: dict kind -> T x top (-1 none)"""
    out={k:np.full((d.T,top),-1,np.int16) for k in kinds}; F={k:d.__dict__[k] for k in FACTS+(MORE if W else ())}; cur={k:np.full(d.N,np.nan) for k in F}; mon=np.full(d.N,-1); qu=np.full(d.N,np.nan); ep=np.full(d.N,np.nan); live=np.zeros(d.N,bool)
    rng=np.random.default_rng(seed) if seed is not None else None; rnd=np.full(d.N,np.nan); bb=d.buy if buy is None else buy
    B=np.where(bb>0,bb+lag,10**6) if speed else np.full((d.M,d.N),10**6); B=np.minimum(B,d.entix[:,None]); early=B<d.entix[:,None]
    prev=np.vstack([np.zeros((1,d.N)),d.V[:-1]]); inb=(d.board==board) if board is not None else np.isfinite(d.board)
    ok=np.isfinite(d.sue)&np.isfinite(d.rec)&inb&np.where(early,prev>=amin,d.V>=amin)     # value traded: last month's signal day when the notice comes before this month's
    P={}
    for m in range(m0,d.M):
        for t in np.unique(B[m]): P.setdefault(int(t),[]).append(m)
    for t in range(1,d.T):
        for m in P.get(t,()):
            new=B[m]==t; end=t>=d.entix[m]; good=new&ok[m]; mon[good]=m; live[new&~ok[m]]=False; live[good]=True
            src=m if end else m-1; pe=d.pe[src]; e=np.where(np.isfinite(pe),np.where(pe>0,1/np.where(pe>0,pe,1),0.),np.nan)*d.CF[d.sigix[src]]/d.CF[t-1]; ep[good]=e[good]; qu[good]=-d.V[src][good]
            if rng is not None: rnd[good]=rng.random(good.sum())
            if end: live[mon<m]=False      # nothing published by the deadline: out
            peers=live&(mon==m)
            for k,v in F.items():
                if peers.sum()>=minpeers: cur[k]=np.where(peers,prank(np.where(peers,v[m],np.nan)),cur[k])
                else: ref=np.sort(v[m-1][ok[m-1]&np.isfinite(v[m-1])]); cur[k]=np.where(good,np.searchsorted(ref,v[m])/max(len(ref),1),cur[k])   # too few peers yet: rank in last month's list
        if live.sum()<100: continue
        rk=[cur[k] for k in FACTS]; sc={'sue':cur['sue'],'four':np.nanmean(rk,0)}
        if 'mix' in kinds or extra or W: a=prank(np.where(live,ep,np.nan)); b=prank(np.where(live,d.mom[t-1],np.nan)); sc['mix']=np.nanmean(rk+[a,b],0)
        if W:
            c1=d.CF[t-1]; f={**cur,'ep':a,'mom6':b,'rev1':prank(np.where(live,-(c1/d.CF[max(t-22,0)]),np.nan)),'mom12':prank(np.where(live,c1/d.CF[max(t-252,0)],np.nan)),'quiet':prank(np.where(live,qu,np.nan))}; x=np.nan_to_num(np.stack([f[k] for k in FL],1)-.5)
            for k in W[int(d.y[t])]: sc[k]=x@W[int(d.y[t])][k]
        if extra: sc.update(extra(d,t,live,rk,mon,a,b))
        if rng is not None: sc={k:rnd for k in kinds}
        for k in kinds:
            s=np.where(live&np.isfinite(sc[k]),-sc[k],9.); o=np.argsort(s,kind='stable')[:top]; out[k][t]=np.where(s[o]<9,o,-1)
    return out
def book(d,o,K,keep,fee=.001,tax=.003,ticks=1.,slip=0.,mult=1.,detail=False,brake=None,only=None):
    """slots of 1/K; sells then buys at the open, equal parts again on round 20's monthly entry day. Daily close-to-close returns after costs. only: days on which it may trade."""
    T=d.T; w={}; cash=1.; nav=np.full(T,np.nan); H=[]; last=1.; ent=set(d.entix[d.entix<T].tolist()); lp={}; seen={}; tn=0.; s0=int(np.argmax((o>=0).sum(1)>100))
    for t in range(s0,T):
        O=d.O[t]; C=d.C[t]; RO=d.RO[t]; row=o[t].tolist(); on=not(brake is not None and brake[t]); top=set(i for i in row[:keep*K] if i>=0) if on else set()
        tc=lambda i:mult*(fee+slip+ticks*tick(RO[i])/RO[i])
        for i in list(w):
            if O[i]==O[i]: lp[i]=O[i]; seen[i]=t
            elif t-seen[i]>60: cash+=w[i]*lp[i]*.7; del w[i]    # left the board: booked at -30%
        if only is None or t in only:
            for i in list(w):
                if i not in top and seen[i]==t and not d.dn[t,i]: v=w.pop(i)*O[i]; cash+=v*(1-tc(i)-mult*tax); tn+=v/last
            eq=cash+sum(u*lp[i] for i,u in w.items()); g=eq/K; even=t in ent and on
            if even:
                for i in w:
                    v=w[i]*lp[i]
                    if v>g*1.02 and seen[i]==t and not d.dn[t,i]: cash+=(v-g)*(1-tc(i)-mult*tax); tn+=(v-g)/last; w[i]=g/O[i]
            for i in row:
                if len(w)>=K or i<0 or i not in top: break
                if i in w or O[i]!=O[i] or d.up[t,i]: continue
                v=min(g,cash)
                if v<g*.2: break
                w[i]=v*(1-tc(i))/O[i]; lp[i]=O[i]; seen[i]=t; cash-=v; tn+=v/last
                if detail: H.append((t,i))
            if even:
                for i in w:
                    v=w[i]*lp[i]
                    if v<g*.98 and cash>0 and seen[i]==t and not d.up[t,i]: x=min(g-v,cash); cash-=x; tn+=x/last; w[i]+=x*(1-tc(i))/O[i]
        for i in w:
            if C[i]==C[i]: lp[i]=C[i]
        last=cash+sum(u*lp[i] for i,u in w.items()); nav[t]=last
    r=np.full(T,np.nan); r[s0+1:]=nav[s0+1:]/nav[s0:-1]-1; return (r,tn/((T-s0)/244),H) if detail else r
def stat(r):
    r=r[np.isfinite(r)]; e=np.cumprod(1+r); return (e[-1]**(244/len(r))-1)*100,r.mean()/r.std()*244**.5,(1-e/np.maximum.accumulate(np.r_[1,e])[1:]).max()*100
def years(r,y): return ' '.join(f'{q%100:02d}:{(np.nanprod(1+r[y==q])-1)*100:.0f}' for q in sorted(set(y)) if np.isfinite(r[y==q]).any())
VERS=[(s,K,k) for s in('sue','four','mix') for K in(10,20,40) for k in(1,2,4)]
def chain(R,y,c0,vers=None):
    vs=list(vers or R); X=np.array([R[v] for v in vs]); out=np.full(X.shape[1],np.nan); ch={}
    for Y in range(c0,int(y.max())+2):
        q=(y<Y)&np.isfinite(X).all(0); s=X[:,q].mean(1)/X[:,q].std(1); b=int(np.argmax(s)); ch[Y]=vs[b]; out[y==Y]=X[b,y==Y]
    return out,ch
