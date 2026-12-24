import pandas as pd
D='./scripts/research/round21/review_physical_weekly/data/'
i=pd.read_parquet(D+'insp.parquet'); e=pd.read_parquet(D+'esr.parquet')
i['mt']=pd.to_numeric(i.mt)
g=i.assign(k=i.grain+'|'+i['class'].fillna('-')).groupby('k').mt.agg(['sum','count']).sort_values('sum',ascending=False).head(14); print(g)
print(i.date.dt.dayofweek.value_counts().to_dict(), i.date.drop_duplicates().sort_values().diff().dt.days.value_counts().to_dict())
print(e.groupby('commodity').date.agg(['min','max','nunique']).to_string())
print(e.date.dt.dayofweek.value_counts().to_dict())
print(i.groupby(i.date.dt.year).date.nunique().to_dict())
w=e.groupby(['commodity','date']).agg(x=('wkexportscmy','sum'),n=('netsalescmy','sum'),o=('outsalescmy','sum'),nn=('netsalesnmy','sum'))
print(w.groupby([w.index.get_level_values(0),w.index.get_level_values(1).year]).n.agg(['count','mean']).unstack(0)['mean'].round(-3).tail(29).iloc[:,:8].to_string()[:1800])
f=pd.read_parquet('./scripts/research/round20/review_macro_new/data/fut.parquet')
c=['CORN','SOYBEAN','WHEAT','REDWHEAT','SOYMEAL','SOYOIL']; f=f[c]
print(f.groupby(f.index.year).agg(lambda s:(s.abs()<1e-12).sum()+s.isna().sum()).tail(37).T.to_string()[:1500]); print(f.index[-3:],f.dtypes.to_dict())
