"""Names whose reverse splits are missing in LSE's list: factor from the cent grid -> data/miss.parquet (sym, m, f), price of the date = raw / f"""
import numpy as np,pandas as pd,pyarrow.parquet as pq
from pathlib import Path
H=Path(__file__).resolve().parent; D=H/'data'
r=pq.read_table(D/'p.parquet',columns=['sym','d','pc','raw','nq'],filters=[('adv','>=',5e7),('d','>=',pd.Timestamp('2013-01-01'))]).to_pandas(); r['m']=r.d.dt.to_period('M').dt.to_timestamp().astype('datetime64[us]'); r['f']=r.pc/r.raw
g=r.groupby(['sym','m']).agg(lse=('f','median'),raw=('raw','median'),nq=('nq','first'),n=('d','size')).reset_index().merge(pd.read_parquet(D/'true.parquet'),on=['sym','m'],how='left').sort_values(['sym','m'])
g['q']=g.k/g.lse; out=[]
for s,v in g.groupby('sym',sort=False):
    q=v.q.where(v.q>=.9).copy(); q=q.mask((q<1.4),1.0).round(2)
    if (q>1).sum()==0: continue
    q=q.bfill(limit=3).ffill(limit=3); q=q.rolling(5,center=True,min_periods=1).median(); q=np.maximum.accumulate(q.fillna(1).values[::-1])[::-1]  # only reverse splits can be missing upward: the factor falls with time
    out.append(v[['sym','m','raw','nq','n']].assign(f=q))
o=pd.concat(out); o=o[o.f>1.4]; o['price']=o.raw/o.f; o[['sym','m','f']].to_parquet(D/'miss.parquet',index=False)
print('names',o.sym.nunique(),'Nasdaq',o[o.nq].sym.nunique(),'stock-days',o.n.sum(),'of',len(r),'| under $5 at true price: days',o[o.price<5].n.sum(),'names',o[o.price<5].sym.nunique())
for t in ('KUST','PARA','SUNE','HIND','ZSTK','SPRB','DBGI','VIVS','NHP','FRMM','FFAI','VRM','OVV','FLG','GOEV','NKLA','BLUE','TTOO'): v=o[o.sym==t]; print(t,'raw',g[g.sym==t].raw.max(),'f',v.f.unique()[:5].tolist(),'true price',v.price.round(2).min() if len(v) else None,v.price.round(2).max() if len(v) else None)
u=g[(g.raw>1500)&~g.set_index(['sym','m']).index.isin(o.set_index(['sym','m']).index)]; print('raw>1500 and no factor:',u.groupby('sym').raw.max().round(0).to_dict())
