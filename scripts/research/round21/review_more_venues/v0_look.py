import pandas as pd, pathlib, numpy as np
R=pathlib.Path("scripts/research/round21/more_venues/data")
f=sorted((R/"okx").glob("*.parquet")); print(len(f))
a=[]
for p in f:
    x=pd.read_parquet(p); g=x.groupby("col").t.agg(["min","max","count"]); a.append((p.stem,str(g["min"].min())[:10],str(g["max"].max())[:10],int(g["count"].min()),str(list(g.index))))
d=pd.DataFrame(a,columns=["c","min","max","n","cols"]); print(d["min"].str[:7].value_counts().sort_index().to_string()); print(d["max"].value_counts().head()); print(d.cols.value_counts())
x=pd.read_parquet(R/"okx/BTC.parquet"); print(x[x.col=="ls"].sort_values("t").iloc[[0,1,-3,-2,-1]], x.dtypes)
z=np.load("scripts/research/round20/review_insider_crypto/data/panel.npz",allow_pickle=True)
for k in z.files: print(k,z[k].shape,z[k].dtype)
print(z["days"][[0,-1]],z["grid"][[0,-1]])
for f in ("returns_lean_okx_listed","returns_lean_gate_okx","returns_carry_third_per_exchange"):
    x=pd.read_csv(R.parent/(f+".csv")); print(f,x.shape,list(x.columns)); print(x.iloc[[0,1,-2,-1]])
