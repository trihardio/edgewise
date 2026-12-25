import pandas as pd, numpy as np
D='scripts/research/round23/wildcard/data/'
for m in ['2017-06','2020-06','2023-02','2026-03']:
    d=pd.read_parquet(D+f'lop/{m}.parquet'); y=m[:4]
    l=pd.read_parquet(f'data/cache/lit_amd/raw/USDJPY_1m_{y}.parquet',columns=['time','open','close']).set_index('time')
    best=None
    for sh in (0,240,300):
        a=d.copy(); a.index=a.index+pd.Timedelta(minutes=sh); j=a.join(l,rsuffix='_l',how='inner'); c=j.open.diff().corr(j.open_l.diff())
        if best is None or c>best[1]: best=(sh,c,j)
    sh,c,j=best; r=(j.open_l-j.open)/j.spread_avg.clip(lower=1e-4)
    print(m,'shift',sh,'corr %.3f'%c,'median (LSE-Duka open)/spread %.2f'%r.median(),'q25/75 %.2f %.2f'%(r.quantile(.25),r.quantile(.75)),'spread med bp %.2f'%(j.spread_avg/j.open*1e4).median(), 'diff bp %.3f'%((j.open_l-j.open)/j.open*1e4).median())
