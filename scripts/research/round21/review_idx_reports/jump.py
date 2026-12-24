import numpy as np, pandas as pd
z = np.load(__import__("pathlib").Path(__file__).resolve().parents[2] / "round19/ml_idx/data/px.npz"); ix = pd.DatetimeIndex(z["idx"]); C, R, O, v = z["Cf"], z["R"], z["O"], z["v20"]; r = C[1:] / C[:-1] - 1
i, j = np.where((abs(r) > .36)); k = ix[i + 1].year >= 2019; i, j = i[k], j[k]; d = pd.Series(ix[i + 1]).value_counts(); print(d.head(6)); t = d.index[0]; a = ix.get_loc(t)
s = [(z["cols"][q], C[a - 1, q], C[a, q], R[a - 1, q], R[a, q], round(float(v[a - 1, q]) / 1e9, 2)) for q in j[i + 1 == a]]; print(s[:12]); print("liquid among them", sum(x[5] >= 1.5 for x in s))
for p, q in zip(i, j):
    if ix[p + 1] != t and np.nan_to_num(v[p, q]) > 1e9: print(ix[p + 1].date(), z["cols"][q], C[p, q], C[p + 1, q], R[p, q], R[p + 1, q])
