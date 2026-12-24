import pandas as pd, numpy as np
D="scripts/research/round19/us_factory/data/"
f=pd.read_parquet(D+"fe.parquet"); print(len(f), list(f.columns)); z=np.load(D+"Q.npz"); print({k:z[k].shape for k in z.files})
