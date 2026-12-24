import pandas as pd
S='scripts/research/'
d=pd.read_parquet(S+'round21/physical_weekly/data/insp.parquet'); d['date']=pd.to_datetime(d.date); print('insp',d.groupby('grain').date.agg(['min','max','size']).to_string()); print(d.date.dt.day_name().value_counts().to_dict())
d=pd.read_parquet(S+'round21/physical_weekly/data/sales.parquet'); d['date']=pd.to_datetime(d.date); print('sales',d.groupby('commodity').date.agg(['min','max','nunique']).to_string()); print(d.date.dt.day_name().value_counts().to_dict())
for f in ('esr','esr_all'):
    d=pd.read_parquet(S+f'round20/macro_new/data/{f}.parquet'); print(f,d.shape,d.index.name,list(d.columns)[:14]); print(d.tail(2).to_string()[:500])
d=pd.read_parquet(S+'round20/macro_new/data/cpc_dd.parquet'); print(d.file.unique(), d.region.nunique(), list(d.region.unique())[-12:], d.day.min(), d.day.max())
d=pd.read_parquet(S+'round20/macro_new/data/lme.parquet'); s=d[('Cu','stock')] if isinstance(d.columns,pd.MultiIndex) else d.iloc[:,2]; print(s.isna().sum(), s.describe().round(0).to_dict())
