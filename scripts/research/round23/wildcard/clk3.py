from fxlib import *
a=np.log(panel().USDJPY_c).diff()
for m in ('2017-02','2018-07','2019-01','2020-07','2021-03','2022-07','2023-11','2024-01','2024-07','2025-07','2026-01','2026-07'):
    d=pd.read_parquet(H/f'data/lop/{m}.parquet'); d=d if 'minute' in d.columns else d.reset_index(); i=pd.DatetimeIndex(d.minute); i=i.tz_convert('UTC').tz_localize(None); q=np.log(pd.Series(d.close.values,i)).diff(); q=q[~q.index.duplicated()]; A=a[str(i.min()-pd.Timedelta(days=2)):str(i.max()+pd.Timedelta(days=2))]
    r={}
    for h in range(-840,841,30):
        z=q.copy(); z.index=z.index+pd.Timedelta(minutes=h); r[h]=A.corr(z)
    b=sorted(r.items(),key=lambda x:-x[1])[:2]; print(m,'rows',len(q),'first',i[0],'best shift minutes',[(k,round(v,2)) for k,v in b],'at 0: %.2f'%r[0], 'close',d.close.iloc[1000],'ours',round(float(np.exp(np.log(panel().USDJPY_c).asof(i[1000]))),3))
