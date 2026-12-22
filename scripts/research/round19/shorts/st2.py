import pandas as pd,numpy as np
t=pd.read_parquet("data/each.parquet"); t["y"]=t.t.dt.year
t["new"]=(t.f_age-t.f_age_own).abs()<30
for lo,hi in ((3,40),(41,180)):
    s=t[(t.f_age_own>=lo)&(t.f_age_own<=hi)]
    print("==",lo,hi,len(s)); r=[]
    for f in [c for c in t if c.startswith("f_")]+["dist"]:
        x=s[f]; q=x.groupby(s.y).rank(pct=True); b=np.ceil(q*4)
        g=s.groupby([s.y,b])["RH_v0"].mean().unstack(); g2=s.groupby(b)["RH_plain60"].mean()
        r.append([f]+[round(v,2) for v in s.groupby(b)["RH_v0"].mean()]+["|"]+[round(v,2) for v in g2]+["|"]+[round(v,2) for v in (g[1]-g[4]).loc[2021:]])
    print(pd.DataFrame(r).to_string(index=False,header=False))
    print(s.groupby(["y","new"])["RH_v0"].agg(["mean","size"]).unstack().round(2).to_string())
