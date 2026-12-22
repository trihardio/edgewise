import pandas as pd,numpy as np
t=pd.read_parquet("data/each.parquet"); t["y"]=t.t.dt.year; t=t[(t.y>=2020)]
cols=["R_v0","RH_v0","RH_wide","RH_plain60","R_plain60"]
b=pd.cut(t.f_age_own,[2,4,7,10,14,18,24,32,45,60,90,120,180])
print(t.groupby(b,observed=True)[cols].mean().round(3).assign(n=t.groupby(b,observed=True).size()))
print(t.pivot_table(index=b,columns="y",values="RH_v0",observed=True).round(2))
print(t.pivot_table(index=b,columns="y",values="RH_plain60",observed=True).round(2))
