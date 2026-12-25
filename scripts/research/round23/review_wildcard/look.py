import pyarrow.parquet as pq, pandas as pd, glob, os
D='scripts/research/round23/wildcard/data/'
for f in ['fx1m','h_usdjpy','h_eurusd','uj','uj_hl','spread','me_px','path']:
    p=pq.ParquetFile(D+f+'.parquet'); print(f,p.metadata.num_rows,p.metadata.num_row_groups,[(c.name,str(c.type)) for c in p.schema_arrow][:12])
    print(next(p.iter_batches(3)).to_pandas().to_string())
print(os.listdir(D+'lop')[:5]); 
for s in sorted(os.listdir(D+'lop')):
    q=D+'lop/'+s; print(s, len(os.listdir(q)) if os.path.isdir(q) else os.path.getsize(q))
    
print([ (x,os.path.getsize(x)) for x in glob.glob('data/cache/lit_amd/raw/*')][:20])
