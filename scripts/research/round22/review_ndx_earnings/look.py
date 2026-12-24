import duckdb, numpy as np, os
from pathlib import Path
B=Path(__file__).resolve().parents[2]
d=B/"round22/ndx_earnings/data"
q=duckdb.sql
for m in ("2016-02","2024-08"):
    print(q(f"describe select * from '{d}/min3/{m}.parquet'").df()[['column_name','column_type']].values.tolist())
    print(q(f"select * from '{d}/min3/{m}.parquet' limit 4").df().to_string())
print(q(f"describe select * from '{B}/round20/us_text/data/k8.parquet'").df()[['column_name','column_type']].values.tolist())
print(q(f"select * from '{B}/round20/us_text/data/k8.parquet' limit 4").df().to_string())
print(open(d/"min_order.txt").read()[:300])
u=B/"round19/us_factory/data"
z=np.load(u/"meta.npz",allow_pickle=True); print({k:(z[k].shape,z[k].dtype) for k in z.files}); print(z['days'][[0,-1]])
for k in ("R","P","O","DV","MC","DV20","Pf"): a=np.load(u/f"{k}.npy",mmap_mode='r'); print(k,a.shape,a.dtype)
z=np.load(d/"pan.npz",allow_pickle=True); print({k:(z[k].shape,z[k].dtype) for k in z.files})
z=np.load(d/"sym.npz",allow_pickle=True); print({k:(z[k].shape,z[k].dtype) for k in z.files})
z=np.load(d/"qo.npz",allow_pickle=True); print({k:(z[k].shape,z[k].dtype) for k in z.files})
