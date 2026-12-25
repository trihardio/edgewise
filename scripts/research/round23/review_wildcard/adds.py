"""What my rebuilt chain adds to round 22's aggressive account at the same bad-case fall (worst 1 in 20 of 3-year block draws). Fix Clock fixed at 2x money, account scaled."""
import pandas as pd, numpy as np
R='scripts/research/round23/review_wildcard/data/'
a=pd.read_csv('scripts/research/round22/portfolio/returns_aggressive.csv',index_col=0,parse_dates=True).ret[:'2026-12-10']; y0=pd.read_csv(R+'r_all.csv',index_col=0,parse_dates=True).ret.reindex(a.index).fillna(0)
print('corr',round(a.corr(y0),3)); a=np.log1p(a); a=a-a.mean()+np.log(1.176)/365
rng=np.random.default_rng(7); B=30; n=1095; s=rng.integers(0,len(a)-B,(2000,n//B+1)); I=(s[:,:,None]+np.arange(B)).reshape(2000,-1)[:,:n]
def bad(x): c=np.cumsum(x.values[I].astype('f4'),1); return np.quantile(1-np.exp((c-np.maximum(np.maximum.accumulate(c,1),0)).min(1)),.95)
b=bad(a); print('base fall %.1f%%'%(b*100))
for nm,e in (('rebuilt 2.13%',.0213),('+0.5 bp cost 1.44%',.0144),('half 1.07%',.0107),('2x costs 0.19%',.0019)):
    z=(y0-y0.mean()+e/365)*2; k=1.
    for _ in range(10): k*=b/bad(a*k+z)
    print(nm,'scale %.2f adds %+.1f'%(k,(np.exp((a*k+z).mean()*365)-1)*100-17.6))
