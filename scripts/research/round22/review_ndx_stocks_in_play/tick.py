"""Own reading of the first six seconds of ticks (3,000 candidates, 150 random days since 2022): is the largest print the auction, and what does the bar's open cost?"""
import glob,numpy as np,pandas as pd,pyarrow.parquet as pq
from pathlib import Path
H=Path(__file__).resolve().parent; D=H/'data'; L=H.parent/'ndx_stocks_in_play/data'
z=pd.concat([pd.read_parquet(f) for f in glob.glob(str(L/'auction3/part_*.parquet'))]).drop_duplicates(['d','ls','s','price','size']).reset_index(drop=True); p=pd.read_parquet(L/'picks_auction3.parquet'); p['d']=p.d.astype('datetime64[us]'); z['d']=z.d.astype('datetime64[us]')
x=pq.read_table(D/'p.parquet',columns=['sym','d','o','h','l','c','v','pc','atr','adv','raw','sday','gap','nq'],filters=[('d','>=',pd.Timestamp('2022-01-01'))]).to_pandas()
n=z.groupby(['d','ls']).size(); print('ticks a name: max',n.max(),'top counts',n.value_counts().head(3).to_dict(),'| last tick second, median',round(z.groupby(['d','ls']).s.max().median(),2))
a=z.groupby(['d','ls','s','price'],as_index=False)['size'].sum(); b=a.loc[a.groupby(['d','ls'])['size'].idxmax()].rename(columns={'price':'ax','s':'as','size':'asz'}); f=z.sort_values('s',kind='stable').groupby(['d','ls']).agg(first=('price','first'),fs=('s','first'),tot=('size','sum')).reset_index()
q=p.merge(x,on=['sym','d'],how='left').merge(b,on=['d','ls'],how='left').merge(f,on=['d','ls'],how='left'); print('candidates',len(q),'in my panel',q.o.notna().sum(),'with ticks',q.ax.notna().sum())
q['r']=q['first']/q.o; q['vsh']=q.asz/q.v; q['run']=q.asz/q.tot
print('largest print: share of the day volume quantiles 10/50/90 %',(q.vsh.quantile([.1,.5,.9])*100).round(3).tolist(),'| share of the first six seconds',q.run.quantile([.1,.5,.9]).round(2).tolist(),'| second',q['as'].quantile([.1,.5,.9]).round(2).tolist())
print('dollars of the largest print 10/50/90',(q.asz*q.ax).quantile([.1,.5,.9]).round(0).tolist())
off=q[(q.r-1).abs()>.03][['d','sym','side','o','h','l','c','pc','first','ax','r','v','asz']]; print('first tick over 3% from the bar',len(off)); print(off.assign(d=off.d.dt.strftime('%y%m%d')).round(3).to_string(index=False,max_rows=45))
q.to_parquet(D/'tick.parquet',index=False)
