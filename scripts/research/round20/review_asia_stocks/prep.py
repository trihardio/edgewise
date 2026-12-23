"""Raw files -> three tidy panels. Own code, written before the lab's code was opened."""
import pandas as pd, glob, numpy as np
D='../asia_stocks/data/tw/'
def load(pat,cols=None):
    out=[]
    for f in sorted(glob.glob(D+pat)):
        d=pd.read_parquet(f); d['fm']=f[-15:-8] if False else f.split('_')[-1][:7]; out.append(d)
    return pd.concat(out,ignore_index=True)
for b,p in (('sii','pair_*'),('otc','opair_*')):
    d=load(p+'.parquet'); d=d[d.code.str.fullmatch(r'[1-9]\d{3}')]; d.to_parquet(f'data/px_{b}.parquet'); 
    g=d.groupby('fm').date.agg(['min','max','nunique'])
    print(b,len(d),g['nunique'].value_counts().to_dict(),'day of month min',g['min'].dt.day.min(),g['min'].dt.day.max())
    print(' gaps', pd.period_range(g.index[0],g.index[-1],freq='M').difference(pd.PeriodIndex(g.index,freq='M')).tolist())
    d['y']=d.date.dt.year; d['noopen']=~(d.open>0); d['flat']=(d.high==d.low)&(d.vol>0); d['dup']=d.duplicated(['date','code'])
    print(d.groupby('y').agg(n=('code','nunique'),noopen=('noopen','mean'),flat=('flat','mean'),dup=('dup','sum'),pe0=('pe' if 'pe' in d else 'close',lambda s:(~(s>0)).mean())).round(3).to_string())
for b in('sii','otc'):
    r=load(f'rev_{b}_*.parquet'); r['b']=b; r.to_parquet(f'data/rev_{b}.parquet')
    print('rev',b,len(r),r.groupby(r.period.str[:4]).code.nunique().to_dict(), 'dup',r.duplicated(['period','code']).sum(),'fm==period',(r.fm==r.period).mean())
