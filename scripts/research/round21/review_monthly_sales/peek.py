import pandas as pd,glob
L='scripts/research/round21/monthly_sales/data/'
f=sorted(glob.glob(L+'cn/*.parquet')); print(len(f),f[0],f[-1])
for x in (f[0],f[-1]):
    d=pd.read_parquet(x); print(d.shape); print(d.dtypes.to_string()); print(d.head(2).T.to_string()[:900])
for g in('px','pxfm'):
    fs=sorted(glob.glob(L+g+'/*')); x=fs[5]; print(len(fs),x)
    if x.endswith('parquet'): d=pd.read_parquet(x); print(d.shape,d.head(2).to_string()[:500])
    else: print(open(x).read()[:300])
for x in ('px_sii','px_otc','rev_sii','rev_otc','fm_sales'):
    d=pd.read_parquet(f'scripts/research/round20/review_asia_stocks/data/{x}.parquet'); print(x,d.shape); print(d.tail(1).T.to_string()[:600])
