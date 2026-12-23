import numpy as np, pandas as pd, pathlib
A=pathlib.Path("../idx_improve/data/np"); g=lambda n: np.load(A/f"{n}.npy",mmap_mode="r"); idx=pd.DatetimeIndex(g("idx")); cols=[str(c)[4:] for c in np.load(A/"cols.npy",allow_pickle=True)]
j=cols.index("BBRI"); print({n:(g(n).dtype,g(n).shape) for n in ("O","C","R","tick","tr","ara","v20")}); t=idx.searchsorted(pd.Timestamp("2026-12-10"))
print(pd.DataFrame({n:np.asarray(g(n)[t:t+8,j]) for n in "O H L C R tick v20 a14 a22 h22 ma100 rsm r5 U tr ara nosell".split()},index=idx[t:t+8]).to_string())
z=np.load("data/panel.npz"); d=pd.DatetimeIndex(z["days"]); k=list(z["names"]).index("BBRI"); s=d.searchsorted(pd.Timestamp("2026-12-10")); print(pd.DataFrame({n:z[n][s:s+8,k] for n in ("O","H","L","C","R","prev","src")},index=d[s:s+8]).to_string())
p=np.load("../../round19/ml_idx/data/px.npz",allow_pickle=True); pc=[str(c)[4:] for c in p["cols"]]; pi=pd.DatetimeIndex(p["idx"]); u=pi.searchsorted(pd.Timestamp("2026-12-10")); print(p["R"][u:u+5,pc.index("BBRI")], p["O"][u:u+5,pc.index("BBRI")])
