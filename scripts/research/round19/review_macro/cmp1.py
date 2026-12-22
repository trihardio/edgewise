import pandas as pd,numpy as np
L='../macro/data/'
p=pd.read_parquet(L+'p_chg.parquet'); m=pd.read_parquet('data/my_chg.parquet'); r=pd.read_parquet('data/my_roll.parquet')
for n in ['US30','SILVER','DOW']:
    d=pd.read_parquet(L+f'mult/{n}.pq'); d.index=pd.DatetimeIndex(d.index).normalize()
    a=pd.concat([m[n],p[n],r[n]],axis=1,keys=['mine','lab','roll']).dropna(how='all'); a['d']=a.mine-a.lab
    b=a[a.d.abs()>1e-6*a.mine.abs().mean()]
    print(n,'days differ',len(b),'of which roll days',int(b.roll.sum()),'mine NaN',int((a.mine.isna()&a.lab.notna()).sum()),'lab NaN',int((a.lab.isna()&a.mine.notna()).sum()))
    t=b.d.abs().sort_values().index[-2:]; print(b.loc[t].to_string())
    for x in t[-1:]: i=d.index.get_loc(x); print(d.iloc[i-2:i+2].to_string())
