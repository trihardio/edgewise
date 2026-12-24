"""Book against the market: TAIEX fund 0050 with dividends, the average liquid stock of both boards, and the same book with the market sold short (futures at 2% a year cash rate earned on nothing: costs 0.5% a year, beta from the past 250 days)."""
from sim import *; import pickle,sys,json
def bench():
    j=json.load(open(H.parents[1]/'round20/review_asia_stocks/data/y_0050.TW.json'))['chart']['result'][0]; s=pd.Series(j['indicators']['adjclose'][0]['adjclose'],pd.to_datetime(np.array(j['timestamp'])+28800,unit='s').normalize()).dropna(); return s[~s.index.duplicated()]
def hedge(r,m,rf=.015,cost=.005):
    n=len(r); b=np.full(n,np.nan); R=pd.Series(r); M_=pd.Series(m); b=(R.rolling(250,min_periods=120).cov(M_)/M_.rolling(250,min_periods=120).var()).shift(1).clip(0,1.5).values; b=np.where(np.isfinite(b),b,.9); return r-b*(m-rf/244)-cost/244
if __name__=='__main__':
    d=load(); s=bench().reindex(pd.to_datetime(d.days)).ffill(); m=s.pct_change().values
    # average stock: names liquid on the last signal day, equal parts, rebuilt monthly
    R=np.zeros_like(d.CF); R[1:]=d.CF[1:]/d.CF[:-1]-1; av=np.full(d.T,np.nan); cur=None
    for t in range(1,d.T):
        k=np.searchsorted(d.entix,t,side='right')-1
        if k>=0: av[t]=np.nanmean(R[t][d.V[k]>=1e7])
    np.savez(H/'data/bench.npz',days=d.days,m=m,av=av); y=d.y; q0=y>=2015
    print('0050 with dividends %.1f/%.2f/%.0f'%stat(np.where(q0,m,np.nan)),years(np.where(q0,m,np.nan),y)); print('average stock %.1f/%.2f/%.0f'%stat(np.where(q0,av,np.nan)),years(np.where(q0,av,np.nan),y))
    for f in sys.argv[1:]:
        days,r,ch=pickle.load(open(H/f'data/chain_{f}.pkl','rb')); q=np.isfinite(r)&np.isfinite(m); X=np.c_[np.ones(q.sum()),m[q],av[q]-m[q]]; b,_,_,_=np.linalg.lstsq(X,r[q],rcond=None); e=r[q]-X@b; se=np.sqrt(np.diag(np.linalg.inv(X.T@X))*e.var()); lev=r[q].std()/m[q].std(); same=lev*m[q]-(lev-1)*.02/244
        h=np.where(q,hedge(np.where(q,r,np.nan),m),np.nan); print(f,'%.1f/%.2f/%.0f'%stat(r),'alpha %.1f%% t %.1f beta %.2f size %.2f'%(b[0]*24400,b[0]/se[0],b[1],b[2]),'| 0050 at same swings %.1f/%.2f'%stat(same)[:2],'| hedged %.1f/%.2f/%.0f'%stat(h),years(h,y))
