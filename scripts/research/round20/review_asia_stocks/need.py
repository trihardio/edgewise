import pandas as pd
P=pd.concat([pd.read_parquet(f'data/px_{b}.parquet').assign(b=b) for b in('sii','otc')]); R=pd.concat([pd.read_parquet(f'data/rev_{b}.parquet') for b in('sii','otc')])
first=P.groupby(['b','fm']).date.transform('min'); s=P[(P.date==first)&(P.val>=1e7)].copy()
have=set(R.period+R.code); s['miss']=~((pd.PeriodIndex(s.fm,freq='M')-1).astype(str)+s.code).isin(have)
g=s[s.miss].groupby('code').agg(n=('fm','size'),a=('fm','min'),z=('fm','max'),name=('name','last')).sort_values('n',ascending=False)
L=P.groupby('code').fm.max(); g['last']=L.reindex(g.index); g.to_csv('data/need.csv')
print(len(g),g.n.sum(),(g['last']<'2026-12').sum(),g[g['last']<'2026-12'].n.sum()); print(g.head(25).to_string()); print(g[g['last']=='2026-12'].head(15).to_string())
