"""My rebuild of the Taiwan sales books, from the written rule and the raw files only (written before the lab's code was opened)."""
import pandas as pd, numpy as np, sys
D='../asia_stocks/data/tw/'
def tick(p):
    return np.select([p<10,p<50,p<100,p<500,p<1000],[.01,.05,.1,.5,1.],5.)
def events():
    out=[]
    for b,pre in(('sii','x'),('otc','ox')):
        ds=[pd.read_parquet(D+f'{pre}_div.parquet').assign(k='div')]+([pd.read_parquet(D+'x_div0.parquet').assign(k='div')] if pre=='x' else [])
        ds+=[pd.read_parquet(D+f'{pre}_cut.parquet').assign(k='cut')]+([pd.read_parquet(D+'x_par.parquet').assign(k='par')] if pre=='x' else [])
        out.append(pd.concat(ds).assign(b=b))
    e=pd.concat(out).drop_duplicates(['date','code','k']); e=e[(e.prev>0)&(e.ref>0)&e.code.str.fullmatch(r'[1-9]\d{3}')]
    return e
def panel(b,extra_rev=None,divtax=.21,delist=-.30,ownrev=False):
    """dict of T x N arrays. t indexes the monthly signal; entry = open of the second session of the pair."""
    P={x:pd.read_parquet(f'data/px_{x}.parquet') for x in('sii','otc')}
    p=P[b]; o=P['otc' if b=='sii' else 'sii']
    fms=sorted(p.fm.unique()); codes=sorted(p.code.unique()); T,N=len(fms),len(codes)
    g=p.groupby('fm').date.agg(['min','max']); sig,ent=g['min'].values,g['max'].values
    def piv(q,which,col):
        gg=q.groupby('fm').date.transform('min' if which=='s' else 'max'); z=q[(q.date==gg)&q.code.isin(codes)]
        return z.pivot(index='fm',columns='code',values=col).reindex(index=fms,columns=codes).values.astype(float)
    p=p.copy()
    if 'sign' in p: p['chgs']=np.where(p.sign.isin(['+','-']),np.where(p.sign=='-',-p.chg.abs(),p.chg.abs()),np.nan); p.loc[p.sign.isna()|(p.sign.astype(str).str.strip()==''),'chgs']=0
    else: p['chgs']=p.chg
    p['refp']=p.close-p.chgs
    A={'C':piv(p,'s','close'),'V':piv(p,'s','val'),'O':piv(p,'e','open'),'Ce':piv(p,'e','close'),'be':piv(p,'e','bid'),'ref':piv(p,'e','refp'),'Ve':piv(p,'e','val')}
    A['listed']=piv(p,'e','vol')>=0
    A['pe']=piv(p,'s','pe') if 'pe' in p else np.full((T,N),np.nan)
    oO,oC=piv(o,'e','open'),piv(o,'e','close'); oO=np.where(oO>0,oO,oC); A['oth']=oO
    # events -> cumulative adjustment between entries (and between signals, for momentum)
    e=events(); e=e[e.code.isin(codes)]; ci={c:i for i,c in enumerate(codes)}
    lt=np.zeros((T,N)); ls=np.zeros((T,N))
    for d,c,pv,rf,k in zip(e.date.values,e.code,e.prev,e.ref,e.k):
        f=(rf+(1-divtax)*(pv-rf))/rf if (k=='div' and pv>rf) else pv/rf
        t=np.searchsorted(ent,d)   # first entry on or after the ex-date
        if t<T: lt[t,ci[c]]+=np.log(f)
        s=np.searchsorted(sig,d)
        if s<T: ls[s,ci[c]]+=np.log(pv/rf)
    A.update(T=T,N=N,fms=fms,codes=np.array(codes),sig=sig,ent=ent,adj=np.cumsum(lt,0),adjs=np.cumsum(ls,0))
    # sales
    R=pd.concat([pd.read_parquet(f'data/rev_{x}.parquet') for x in((b,) if ownrev else(b,'otc' if b=='sii' else 'sii'))]).drop_duplicates(['period','code'])
    if extra_rev is not None: R=pd.concat([R,extra_rev]).drop_duplicates(['period','code'])
    per=[str(q) for q in pd.period_range('2004-01',(pd.Period(fms[-1])-1),freq='M')]
    rp=lambda col:R.pivot(index='period',columns='code',values=col).reindex(index=per,columns=codes).values.astype(float)
    A['rev'],A['py']=rp('rev'),rp('rev_py'); A['per']=per; A['delist']=delist
    return A
def facts(A):
    rev,py=A['rev'],A['py']; M,N=rev.shape
    with np.errstate(all='ignore'):
        yoy=np.where(py>0,rev/py-1,np.nan); F={k:np.full((M,N),np.nan) for k in('sue','rec','acc1','yoy')}; F['yoy']=yoy
        for m in range(M):
            if m>=12:
                h=yoy[m-12:m]; n=np.isfinite(h).sum(0); F['sue'][m]=np.where(n>=12,(yoy[m]-np.nanmean(h,0))/np.nanstd(h,0,ddof=1),np.nan)
            if m>=24: h=rev[m-24:m]; F['rec'][m]=np.where(np.isfinite(h).sum(0)>=24,rev[m]/np.nanmax(h,0),np.nan)
            elif m>=12: h=rev[max(0,m-24):m]; F['rec'][m]=np.where(np.isfinite(h).sum(0)>=12,rev[m]/np.nanmax(h,0),np.nan)
            if m>=3: F['acc1'][m]=yoy[m]-(rev[m-3:m].sum(0)/py[m-3:m].sum(0)-1)
    per={p:i for i,p in enumerate(A['per'])}; idx=np.array([per.get(str(pd.Period(f)-1),-1) for f in A['fms']])
    G={k:np.where((idx>=0)[:,None],v[idx],np.nan) for k,v in F.items()}
    G['ep']=np.where(A['pe']>0,1/np.where(A['pe']>0,A['pe'],1),0.) if np.isfinite(A['pe']).any() else None
    L=np.log(np.where(A['C']>0,A['C'],np.nan))+A['adjs']; m6=np.full(L.shape,np.nan); m6[6:]=np.exp(L[6:]-L[:-6])-1; G['mom6']=m6
    for k in G:
        if G[k] is not None: G[k]=np.where(np.isfinite(G[k]),G[k],np.nan)
    return G
def rank(x,U):
    x=pd.DataFrame(np.where(U,x,np.nan)); return x.rank(axis=1,pct=True).values
SALES=('sue','rec','acc1','yoy')
def scores(A,G,amin=1e7,need=True):
    U=(A['V']>=amin)&np.isfinite(G['sue'])&np.isfinite(G['rec'])
    r={k:rank(v,U) for k,v in G.items() if v is not None}
    import warnings; warnings.simplefilter('ignore')
    mean=lambda ks:np.where(U,np.nanmean([r[k] for k in ks if k in r],0),np.nan)
    return U,{'sue':np.where(U,r['sue'],np.nan),'four':mean(SALES),'mix':mean(SALES+('ep','mom6'))}
def returns(A):
    """gross open-to-open return per name, and flags"""
    T,N=A['T'],A['N']; O=np.where(A['O']>0,A['O'],np.where(A['Ce']>0,A['Ce'],np.nan)); px=np.where(np.isfinite(O),O,A['oth'])
    last=np.full(N,np.nan); q=np.full((T,N),np.nan); gone=np.zeros((T,N),bool)
    later=np.zeros((T,N),bool); seen=np.isfinite(px)
    later[:-1]=np.cumsum(seen[::-1],0)[::-1][1:]>0
    lp=np.log(px)+A['adj']; r=np.full((T,N),np.nan)
    cur=lp[0].copy()
    for t in range(1,T):
        ok=np.isfinite(lp[t]); mv=np.where(ok,np.exp(lp[t]-cur)-1,0.); miss=~ok&np.isfinite(cur)
        end=miss&~later[t]; mv=np.where(end,A['delist'],mv); r[t-1]=np.where(np.isfinite(cur),mv,np.nan); gone[t-1]=end
        cur=np.where(ok,lp[t],np.where(end,np.nan,cur))
    lim=np.where(pd.to_datetime(A['ent'])>=pd.Timestamp('2015-06-01'),.10,.07)[:,None]
    ref=np.where(A['ref']>0,A['ref'],A['C']); up=ref*(1+lim); up=np.floor(up/tick(up)+1e-6)*tick(up); dn=ref*(1-lim); dn=np.ceil(dn/tick(dn)-1e-6)*tick(dn)
    canbuy=(A['O']>0)&~(A['O']>=up-1e-9); cansell=((A['O']>0)&~(A['O']<=dn+1e-9))|(~(A['O']>0)&(A['oth']>0))
    return r,gone,canbuy,cansell,px
def book(A,S,Rr,K,keep,fee=.001,tax=.003,ticks=1.,slip=0.,mult=1.,fill_next=False,detail=False,last=False):
    r,gone,cb,cs,px=Rr; T,N=A['T'],A['N']; w=np.zeros(N); ret=np.full(T,np.nan); to=np.zeros(T); H=[]
    for t in range(T if last else T-1):
        s=S[t]; have=w>1e-9
        if np.isfinite(s).sum()<K: 
            ret[t]=0 if not have.any() else np.nan
            if not have.any(): continue
        order=np.argsort(np.where(np.isfinite(s),-s,9),kind='stable'); rk=np.empty(N,int); rk[order]=np.arange(N); rk[~np.isfinite(s)]=10**6
        stay=have&(rk<keep*K)
        if stay.sum()>K: stay&=rk<np.sort(rk[stay])[K-1]+1
        stuck=have&~stay&~cs[t]
        want=stay.copy(); n=stay.sum()+stuck.sum()
        for i in order:
            if n>=K or not np.isfinite(s[i]): break
            if want[i] or stuck[i]: continue
            if not cb[t,i]:
                if not fill_next: n+=1   # its slot stays in cash
                continue
            want[i]=True; n+=1
        tgt=np.where(want,1/K,0.); tgt=np.where(stuck,w,tgt)
        tgt=np.where(want&have&~cb[t]&(tgt>w),w,tgt); tgt=np.where(want&have&~cs[t]&(tgt<w),w,tgt)
        if tgt.sum()>1: x=want&~stuck; tgt[x]*=(1-tgt[stuck].sum())/tgt[x].sum()
        d=tgt-w; tk=np.where(np.isfinite(px[t]),tick(np.nan_to_num(px[t],nan=50.))/px[t],0)*ticks
        tk=np.nan_to_num(tk); cost=mult*((np.abs(d)*(fee+tk+slip)).sum()+tax*np.maximum(-d,0).sum())
        g=np.nan_to_num(r[t]); gr=(tgt*g).sum(); ret[t]=(1-cost)*(1+gr)-1; to[t]=np.abs(d).sum()
        w=np.where(gone[t],0,tgt*(1+g))/(1+gr)
        if detail: H.append((t,np.flatnonzero(tgt>1e-9),tgt[tgt>1e-9],g[tgt>1e-9]))
    return (ret,to,H) if detail else (ret,to)
def stat(x,per=12):
    x=np.asarray(x); x=x[np.isfinite(x)]; e=np.cumprod(1+x); return dict(cagr=(e[-1]**(per/len(x))-1)*100,sh=x.mean()/x.std(ddof=1)*per**.5,dd=(1-e/np.maximum.accumulate(np.r_[1,e])[1:]).max()*100,n=len(x))
VERS=[(s,K,k) for s in('sue','four','mix') for K in(10,20,40) for k in(1,2,4)]
def chain(rets,A,y0,c0,sel=None):
    """rets: dict version -> monthly array, month t belongs to the year of its entry; choice each January on earlier months"""
    y=pd.to_datetime(A['ent']).year.values; T=len(y); out=np.full(T,np.nan); ch={}
    X=np.array([rets[v] for v in VERS])
    for Y in range(c0,y.max()+2):
        tr=(y<Y)&(y>=y0); tr&=np.isfinite(X).all(0)&(X!=0).any(0); s=X[:,tr].mean(1)/X[:,tr].std(1,ddof=1); b=int(np.argmax(s)); ch[Y]=VERS[b]; out[y==Y]=X[b,y==Y]
    return out,ch
def years(x,A):
    y=pd.to_datetime(A['ent']).year.values; return ' '.join(f'{Y}:{(np.nanprod(1+x[y==Y])-1)*100:.0f}' for Y in range(y.min(),y.max()+1) if np.isfinite(x[y==Y]).any())
