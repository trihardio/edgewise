"""What Pay Day Yen adds to round 22's aggressive account (tested days 2022-26, its mean cut to the plan of 17.6% a year) at the same bad-case fall: worst 3-year fall in the worst 1 of 20 of 3,000 block draws."""
from fxlib import *
a=pd.read_csv(H.parents[1]/'round22/portfolio/returns_aggressive.csv',index_col=0,parse_dates=True).ret; y=pd.read_csv(H/'returns_fix_clock.csv',index_col=0,parse_dates=True).ret
ix=a.index[a.index<='2026-12-10']; a=a[ix]; y=y.reindex(ix).fillna(0); a=np.log1p(a); a=a-a.mean()+np.log(1.176)/365; print('days',len(ix),ix[0].date(),ix[-1].date(),'correlation %.2f'%a.corr(y),'yen on the account\'s 20 worst days %+.2f%% together'%(100*y[a.nsmallest(20).index].sum()))
rng=np.random.default_rng(5); n=1095; B=30; st_=rng.integers(0,len(ix)-B,(3000,n//B+1)); I=(st_[:,:,None]+np.arange(B)).reshape(3000,-1)[:,:n]
def bad(x): c=np.cumsum(x.values[I].astype('float32'),1); return np.quantile(1-np.exp((c-np.maximum(np.maximum.accumulate(c,1),0)).min(1)),.95)
b0=bad(a); print('account alone: plan 17.6%%, bad-case fall %.1f%%'%(100*b0))
for lab,edge in (('chain edge 2.1%',.021),('half of it',.0105),('chain at 2x costs, 0%',.0)):
    for L in (2,3,5):
        m=y.mean(); z=(y-m+edge/365)*L; k=1.
        for _ in range(8): x=a*k+z*k; k*=b0/bad(x)
        g=(np.exp((a*k+z*k).mean()*365)-1)*100; print(lab,f'{L}x: scale {k:.2f}, plan {g:.1f}%, added {g-17.6:+.1f}')
