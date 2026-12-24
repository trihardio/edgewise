import pandas as pd,numpy as np,os,gc
d='scripts/research/round16/p2_data/binance/';O='scripts/research/round21/review_coin_calendar/data/';os.makedirs(O,exist_ok=True)
syms=sorted(f[:-8] for f in os.listdir(d+'1h') if f.endswith('USDT.parquet'))
ix=pd.date_range('2020-01-01','2026-11-30 23:00',freq='h',tz='UTC');n=len(ix)
A={k:np.lib.format.open_memmap(O+k+'.npy',mode='w+',dtype='float32',shape=(len(syms),n)) for k in ['o','h','q','f']}
bad=[]
for i,s in enumerate(syms):
    a=pd.read_parquet(d+f'1h/{s}.parquet',columns=['open','high','close','quote_volume']).reindex(ix)
    v=(a.quote_volume.fillna(0)>0).values
    if not v.any(): v[:]=False
    else:
        l=np.where(v)[0]; m=np.zeros(n,bool); m[l[0]:l[-1]+1]=True; a[~m]=np.nan
        gap=(~v[l[0]:l[-1]+1]).sum()
        j=np.abs(np.log(a.open/a.close.shift(1))).max()
        if gap>48 or j>.3: bad.append((s,int(gap),round(float(j),2)))
    A['o'][i]=a.open; A['h'][i]=a.high; A['q'][i]=a.quote_volume
    A['f'][i]=0
    p=d+f'funding/{s}.parquet'
    if os.path.exists(p):
        f=pd.read_parquet(p); k=((f.index-ix[0])/pd.Timedelta('1h')).values.round().astype(int); ok=(k>=0)&(k<n); np.add.at(A['f'][i],k[ok],f.iloc[ok,0].values.astype('float32'))
for a in A.values(): a.flush()
open(O+'syms.txt','w',encoding='utf8').write('\n'.join(syms)); print(len(syms),len(bad),bad[:40])
