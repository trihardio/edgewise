import numpy as np,pandas as pd,pyarrow.parquet as pq
from pathlib import Path
H=Path(__file__).resolve().parent; D=H/'data'; L=H.parent/'ndx_stocks_in_play/data'
x=pq.read_table(D/'p.parquet',columns=['sym','d','pc','raw','adv','nq'],filters=[('adv','>=',5e7),('d','>=',pd.Timestamp('2013-01-01'))]).to_pandas()
a=pq.read_table(L/'panel.parquet',columns=['sym','d','raw'],filters=[('adv','>=',5e7),('d','>=',pd.Timestamp('2013-01-01'))]).to_pandas().rename(columns={'raw':'lraw'}); a['d']=a.d.astype('datetime64[us]')
y=x.merge(a,on=['sym','d']); print('same raw as lab',((y.raw/y.lraw-1).abs()<1e-3).mean().round(5),len(x),len(a),len(y))
for s in ('FFAI','HUBC','FCEL','FRMM','MULN','NVDA','TSLA'): q=y[y.sym==s]; print(s,q.d.min(),q.pc.max(),q.raw.min(),q.raw.max(),(q.pc/q.raw).round(3).unique()[:6].tolist())
h=y[(y.raw>800)]; print('raw>800 stock-days',len(h)); g=h.groupby('sym').agg(n=('d','size'),mx=('raw','max'),y0=('d','min'),y1=('d','max'),nq=('nq','first')).sort_values('mx',ascending=False); print(g.head(45).to_string())
