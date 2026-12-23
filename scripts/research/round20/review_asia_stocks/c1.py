import pandas as pd, numpy as np
P={b:pd.read_parquet(f'data/px_{b}.parquet') for b in('sii','otc')}; R={b:pd.read_parquet(f'data/rev_{b}.parquet') for b in('sii','otc')}
for b,r in R.items():
    d=r[r.duplicated(['period','code'],keep=False)]
    g=d.groupby(['period','code']).rev.agg(['nunique','size']); print(b,'dup groups',len(g),'differing rev',(g['nunique']>1).sum(), g['size'].value_counts().to_dict(), d.period.str[:4].value_counts().sort_index().to_dict())
    print(d.sort_values(['period','code']).iloc[-4:,:9].to_string())
A=pd.concat(R.values()).drop_duplicates(['period','code'])
both=pd.merge(*[r.drop_duplicates(['period','code'])[['period','code']] for r in R.values()]); print('in both boards same month',len(both))
A['key']=A.period+A.code
last=P['sii'].fm.max()
for b in('sii','otc'):
    p=P[b]; first=p.groupby('fm').date.transform('min'); s=p[(p.date==first)&(p.val>=1e7)].copy()
    per=(pd.PeriodIndex(s.fm,freq='M')-1).astype(str); s['own']=(per+s.code).isin(set(R[b].period+R[b].code)); s['any']=(per+s.code).isin(set(A.key))
    alive=set(P['sii'][P['sii'].fm==last].code)|set(P['otc'][P['otc'].fm==last].code); s['dead']=~s.code.isin(alive)
    print(b, s.groupby(s.fm.str[:4]).agg(n=('code','size'),names=('code','nunique'),own=('own','mean'),any=('any','mean'),dead=('dead','mean'),deadn=('code',lambda c:len(set(c)-alive))).round(3).join(s[s.dead].groupby(s.fm.str[:4]).own.mean().round(3).rename('dead_has_rev')).to_string())
