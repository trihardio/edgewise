"""Look at the stored weights of the two coin books and at the price files."""
import numpy as np, pandas as pd, glob, pyarrow.parquet as pq
B="scripts/research/"
z=np.load(B+"round22/review_coin_books_2/data/panel.npz",allow_pickle=True); print({k:z[k].shape for k in z.files}, z["coins"][:3], z["days"][[0,-1]])
w=np.load(B+"round22/review_coin_books_2/data/w.npz"); print({k:w[k].shape for k in w.files})
for f in glob.glob(B+"round21/vetoes/data/*flow*.parquet")+[B+"round22/paper_gap/data/w_flow_v2.parquet",B+"round17/data/open.parquet",B+"round18/portfolio/cache/flow.parquet"]:
    m=pq.ParquetFile(f); n=m.schema.names; print(f[-45:],m.metadata.num_rows,m.metadata.num_columns,n[:3],n[-2:])
m=sorted(glob.glob(B+"round23/crash_guard/data/m1/*")); print(len(m),[x.split("/")[-1] for x in m][-6:])
q=np.load(m[-1],allow_pickle=True); print({k:(q[k].shape,q[k].dtype) for k in q.files})
