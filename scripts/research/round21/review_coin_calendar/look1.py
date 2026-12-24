import pandas as pd,glob,os
D='scripts/research/round21/coin_calendar/data/'
for d in ['kc','okx','tg','ctrl','fresh','fp','og','snap']:
    f=sorted(os.listdir(D+d)); print(d,len(f),f[:3],f[-2:], sum(os.path.getsize(D+d+'/'+x) for x in f)//1000,'KB')
b=pd.read_parquet(D+'binance_announcements.parquet'); print(b.shape,b.dtypes.to_dict()); print(b.iloc[[5000]].T.to_string()[:900])
for v in ['kc','okx']:
    a=pd.read_csv(D+v+'/all.tsv',sep='\t',header=None,quoting=3); print(v,a.shape); print(a.iloc[[100]].T.to_string()[:600])
    t=pd.to_datetime(pd.to_numeric(a[0 if v=='kc' else 1]),unit='ms'); print(t.min(),t.max(),t.dt.year.value_counts().sort_index().to_dict())
    print(a.isna().sum().to_dict())
