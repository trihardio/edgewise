"""Which stock-days do the lab's filters on the traded move remove?"""
import numpy as np,pandas as pd,pyarrow.parquet as pq
from pathlib import Path
H=Path(__file__).resolve().parent; L=H.parent/'ndx_stocks_in_play/data'
x=pq.read_table(L/'panel.parquet',columns=['sym','d','o','h','l','c','v','pc','adv','atr','raw','gap','sgap','sday','plow','n'],filters=[('adv','>=',5e7),('d','>=',pd.Timestamp('2013-01-01'))]).to_pandas()
x=x[(x.raw>=5)&(x.n>60)]; x['oc']=x.c/x.o-1-x.sday; x['xg']=x.gap-x.sgap
q=pd.read_csv(L/'nasdaqlisted.txt',sep='|'); x['nq']=x.sym.isin(set(q.Symbol.dropna()))
g=x[x.oc.abs()>=.8]; print('day: removed',len(g),'up',(g.oc>0).sum(),'Nasdaq',g.nq.sum(),'by year',g[g.nq].groupby(g.d.dt.year).size().to_dict())
e=g[g.nq].assign(d=g.d.dt.strftime('%y%m%d'),gapA=g.xg/g.atr); print(e.sort_values('oc',ascending=False)[['d','sym','raw','gap','gapA','oc','plow','adv']].round(2).head(28).to_string(index=False))
n=x[x.xg.abs()>=.6]; print('night: removed',len(n),'up',(n.xg>0).sum(),'by year',n.groupby(n.d.dt.year).size().to_dict())
