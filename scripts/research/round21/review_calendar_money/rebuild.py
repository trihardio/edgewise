"""Independent rebuild of 'Auction Clock' from the claim text and raw data only (written before opening the lab's code).
Weight on day d is held from close d-1 to close d."""
import os, re, sys, itertools, numpy as np, pandas as pd
os.chdir(os.path.dirname(os.path.abspath(__file__)))
RD='../../'
OWN=1   # 1: no interest on own cash either while it backs a short (what the lab charges); 0: own cash keeps earning
def px(t):
    u=pd.read_parquet(RD+'round19/us_leverage/data/yahoo.parquet').xs(t,axis=1,level=1)
    u.index=pd.DatetimeIndex(u.index).normalize(); return u.dropna(subset=['Close'])
def rf_daily(idx):
    r=pd.read_parquet(RD+'round19/us_leverage/data/fred.parquet',columns=['DTB3']).DTB3; r.index=pd.DatetimeIndex(r.index); r=r.dropna()
    r=r.reindex(r.index.union(idx)).ffill().reindex(idx).shift(1).bfill()   # yesterday's quote
    days=pd.Series(idx,index=idx).diff().dt.days.fillna(1); d=r/100
    return (d/(1-d*91/360))*days/360
def yrs(t):
    m=re.match(r'(?:(\d+)-Year)?\s*(?:(\d+)-Month)?',str(t)); y=int(m[1] or 0)+int(m[2] or 0)/12; return y
def auctions():
    a=pd.read_csv('data/auctions_raw.csv',dtype=str); a['y']=a.original_security_term.map(yrs).where(lambda s:s>0,a.security_term.map(yrs))
    a['tips']=a.inflation_index_security.eq('Yes'); a=a[a.y.round().isin([10,20,30])]
    a=a[['announcemt_date','auction_date','y','tips']].copy(); a['src']='fd'; return a
def windows(idx,au,n,shorts,u,v,cal):
    """idx = tradable session list incl. future sessions; returns short, long boolean arrays"""
    s=np.zeros(len(cal),bool); l=s.copy()
    for ann,auc in au:
        a=cal.searchsorted(auc); n0=cal.searchsorted(ann)   # announced 11:00 on day n0 -> first close after = n0
        if a>=len(cal): continue
        s[max(a-u,n0+1):a+1]=True; l[a+1:a+1+v]=True
    return s,l
def monthend(cal,k,refund):
    m=pd.Series(1,index=cal); rank=m.groupby(cal.to_period('M')).transform(lambda x:np.arange(len(x),0,-1)).values
    ok=rank<=k
    return ok&(np.isin(cal.month,[2,5,8,11]) if refund else True)
GRID=list(itertools.product([2,3,4,5],[0,3,5],[0,3,5,7,10],[0,1],[0,1]))
GRID=[g for g in GRID if not(g[2]==0 and g[3]==1)]    # refund flag is empty when k=0
def signals(cal,au):
    out=[]
    for u,v,k,ref,tips in GRID:
        x=au if tips else au[~au.tips]
        s,l=windows(None,list(zip(x.ann,x.auc)),None,None,u,v,cal)
        l=l|monthend(cal,k,ref)
        out.append(np.where(s,-1,np.where(l,1,0)))
    return np.array(out,float).T
def ver_ret(sig,r,rf,cost=.0005,bor=.005):
    dw=np.abs(np.diff(sig,axis=0,prepend=0)); days=1/252
    return np.where(sig>0,sig*r[:,None]+(1-sig)*rf[:,None],sig*r[:,None]+(1+OWN*sig)*rf[:,None])-dw*cost-(sig<0)*np.abs(sig)*bor*days
def account(w,r,rf,cost=.0005,bor=.005,band=.05):
    """Shares really held: weight drifts, trade back when off by more than band. w[d] target for holding d."""
    out=np.zeros(len(r)); h=0.; turn=0
    for d in range(len(r)):
        c=0.
        if abs(w[d]-h)>band: c=abs(w[d]-h)*cost; turn+=abs(w[d]-h); h=w[d]
        g=h*r[d]+(1-max(h,0)-OWN*max(-h,0))*rf[d]-max(-h,0)*bor/252-c
        out[d]=g; h=h*(1+r[d])/(1+g)
    return out,turn
def stats(x,rf):
    x=pd.Series(x); eq=(1+x).cumprod(); n=len(x)/252; e=x-rf
    y=((1+x).groupby(x.index.year).prod()-1)*100
    b=y.drop(y.idxmax())
    return dict(cagr=round((eq.iloc[-1]**(1/n)-1)*100,2),sharpe=round(x.mean()/x.std()*252**.5,2),sharpe_x=round(e.mean()/e.std()*252**.5,2),dd=round((1-eq/eq.cummax().clip(lower=1)).max()*100,1),nobest=round((((1+b/100).prod())**(1/len(b))-1)*100,1),years=' '.join(f'{k}:{v:+.0f}' for k,v in y.items()))
def load():
    p=px('TLT'); r=p['Adj Close'].pct_change().fillna(0); idx=p.index
    fut=pd.bdate_range(idx[-1]+pd.Timedelta(days=1),'2027-03-31').difference(pd.to_datetime(['2026-12-25','2027-01-01','2027-01-18','2027-02-15','2027-03-26']))
    cal=idx.append(fut); au=pd.read_csv('data/auctions_all.csv',parse_dates=['ann','auc'])
    return p,r,idx,cal,au
def pick(V,rf,idx,n=20,start=2008):
    e=pd.DataFrame(V,index=idx).sub(rf,axis=0); e=e[e.index>='2002-08-01']; P={}
    for y in range(start,2027):
        z=e[e.index.year<y]; P[y]=(z.mean()/z.std()).sort_values(ascending=False).index[:n].tolist()
    return P
def target(sig,P,idx):
    w=np.zeros(len(idx))
    for y,c in P.items(): m=idx.year==y; w[m]=sig[:len(idx)][m][:,c].mean(1)
    return w
if __name__=='__main__':
    p,r,idx,cal,au=load(); rf=rf_daily(idx); print('grid',len(GRID),'auctions',len(au),au.auc.max())
    S=signals(cal,au); n=len(idx); R=r.values; F=rf.values
    V=ver_ret(S[:n],R,F); P=pick(V,rf,idx); w=target(S,P,idx); m=idx.year>=2008
    for nm,kw in dict(base={},cost2=dict(cost=.001),band0=dict(band=0)).items():
        x,t=account(w[m],R[m],F[m],**kw); print(nm,'turn/yr',round(t/19,1),stats(pd.Series(x,idx[m]),rf[m]))
        if nm=='base': pd.DataFrame({'date':idx[m].date,'ret':x}).to_csv('returns_rebuild.csv',index=False)
    print('hold',stats(r[m],rf[m])); print('picks 2008',[GRID[i] for i in P[2008][:6]]); print('picks 2026',[GRID[i] for i in P[2026][:6]])
