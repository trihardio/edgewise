"""Clock check of every source with one event: the 08:30 New York data releases (peak |return| minute, Fridays), by half year."""
import pandas as pd, numpy as np, pyarrow.parquet as pq, glob
D='scripts/research/round23/wildcard/data/'
def peak(c,name):
    r=np.log(c).diff().abs(); r=r[(r.index.hour>=6)&(r.index.hour<=16)]
    fr=r[r.index.dayofweek==4]
    ny_dst=pd.Series(fr.index.tz_localize('UTC').tz_convert('America/New_York').hour-fr.index.hour,index=fr.index)
    out=[]
    for (y,d),g in fr.groupby([fr.index.year,(ny_dst%24).values]):
        m=g.groupby(g.index.strftime('%H:%M')).mean(); cnt=g.groupby(g.index.strftime('%H:%M')).count(); m=m[cnt>=6]
        out.append(f"{y%100:02d}{'S' if d==20 else 'W'}:{m.idxmax() if len(m) else '-'}")
    print(name,' '.join(out),flush=True)
q=pq.ParquetFile(sorted(glob.glob(D+'lop/*'))[0]); print([(c.name,str(c.type)) for c in q.schema_arrow],q.metadata.num_rows); print(next(q.iter_batches(2)).to_pandas().to_string())
f='data/cache/lit_amd/raw/USDJPY_1m_2020.parquet'; q=pq.ParquetFile(f); print([(c.name,str(c.type)) for c in q.schema_arrow]); print(next(q.iter_batches(2)).to_pandas().to_string())
h=pd.read_parquet(D+'h_usdjpy.parquet',columns=['close'])['close']; peak(h,'hist usdjpy')
print('hist dups',h.index.duplicated().sum(), 'range',h.index[0],h.index[-1])
x=pd.read_parquet(D+'fx1m.parquet',columns=['USDJPY_c'])['USDJPY_c'].dropna(); peak(x,'lse usdjpy'); print('range',x.index[0],x.index[-1])
