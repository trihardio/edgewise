from lib import *
P=Panel('kr'); n=P.names; S=pd.read_parquet(P.p/'spac.parquet'); print(len(S)); j=np.searchsorted(P.codes,S.Code)
C,A,O=[np.array(getattr(P,k)[:,j]) for k in 'CAO']; day=P.dates.to_numpy()[:,None]
live=(day>=S.a.to_numpy('datetime64[ns]'))&(day<=S.b.to_numpy('datetime64[ns]')); C[~live]=np.nan
for t in range(0,len(P.dates),60):
    r=pd.Series(C[t]).dropna()
    if len(r): print(P.dates[t].date(),len(r),r.quantile([0,.1,.25,.5,.75,.9,1]).round(0).astype(int).tolist(),'med value traded KRW m',round(np.nanmedian(A[t][live[t]])/1e6,1))
