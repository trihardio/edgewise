import glob
import pyarrow.parquet as pq
R='scripts/research/'
for g in ['round17/data/*.parquet','round16/p2_data/*.parquet','round16/p2_data/*/*.parquet','round17/venue/data/*/*.parquet','round19/flowbook/data/*.parquet','round19/flowbook/data/*/*.parquet','round17/gap/cache/*.parquet','round17/gap/cache/*/*.parquet']:
    fs=sorted(glob.glob(R+g)); d={}
    for p in fs: d.setdefault(p.rsplit('/',1)[0],[]).append(p)
    for k,v in d.items():
        f=pq.ParquetFile(v[0]); n=f.schema_arrow.names
        print(k.replace(R,''),len(v),v[0].rsplit('/',1)[1],f.metadata.num_rows,len(n),n[:6],n[-2:])
